-- UI/BiZMe.lua: the BiZMe! tab. Per slot, the easiest upgrade you can get now, from ForeverMyBIS's picks.
--
-- A header plate (spec, level, FMB version), three switches (quests, dungeons, auction house), then one row per slot:
-- the slot, the item's icon and name, how to get it, FMB's best for the slot as a reference, an effort chip and a Pin
-- button (the BiZNav arrow). Without FMB, with an FMB version we do not know, or in a fight the list gives way to one
-- line that says so. The logic is BiZMe.lua, the only FMB reader FmbAdapter.lua. Read only apart from the arrow:
-- our own frames, our own tooltip lines, nothing written into the game or into FMB.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local Tab = {}
R2F.BiZMeTab = Tab

local ROW_H = 50
local VIEW_W, VIEW_H = 622, 326
local ICON_FALLBACK = "Interface\\Icons\\INV_Misc_QuestionMark"
local CHIP = { [0] = "BIZME_CHIP_BAGS", "BIZME_CHIP_ROUTE", "BIZME_CHIP_GROUP", "BIZME_CHIP_DUNGEON", "BIZME_CHIP_AH",
  "BIZME_CHIP_OTHER" }
local STATUS = { missing = "BIZME_MISSING", disabled = "BIZME_DISABLED", unsupported = "BIZME_UNSUPPORTED",
  combat = "BIZME_COMBAT" }
local FILTERS = { "quest", "dungeon", "ah" }

local page, scroll, content, status, headLeft, headRight, credit, capRow
local sliders = {}
local rows, boxes = {}, {}
local filters = { quest = true, dungeon = true, ah = true } -- this session only
local last -- the last BiZMe.Build() result
local pending = false

-- The game's name (in its language and quality colour, as a link) and icon, else FMB's English name.
local function itemText(id, item)
  local gameId = item and item.gameId or id
  local name, link = R2F.Item.Info(gameId)
  local icon = select(5, R2F.Item.Instant(gameId))
  return link or name or (item and item.name) or ("#" .. tostring(id)), icon or ICON_FALLBACK
end

local function slotLabel(key)
  return L["BIZME_SLOT_" .. key:upper()] or key
end

local function sourceText(r)
  local kind = r.src and r.src.kind
  if kind == "bags" then return L.BIZME_SRC_BAGS end
  if kind == "ah" then
    return (r.src.unaffordable and L.BIZME_SRC_AH_POOR or L.BIZME_SRC_AH):format(R2F.Gameplay.Money(r.src.price))
  end
  local line = R2F.Fmb.SourceLine(r.id)
  if line then return line end
  -- FMB gave no words: our own short line from its record
  local item = r.item or {}
  if kind == "quest" then
    local loc = item.questLocs and item.questLocs[1]
    if loc and loc.quest then return L.BIZME_SRC_QUEST:format(loc.quest, loc.zone or "?") end
  elseif kind == "drop" and item.dungeons and item.dungeons[1] then
    return L.BIZME_SRC_DROP:format(item.dungeons[1])
  end
  return L.BIZME_SRC_UNKNOWN
end

local function showTip(self)
  local r = self.r2fRow
  if not r then return end
  GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
  local gameId = r.item and r.item.gameId or r.id
  if GameTooltip.SetItemByID then
    GameTooltip:SetItemByID(gameId)
  else
    GameTooltip:AddLine(r.name or tostring(r.id), 1, 1, 1)
  end
  GameTooltip:AddLine(" ")
  GameTooltip:AddLine(L.BIZME_TIP_FMB, 0.7, 0.7, 0.7, true)
  GameTooltip:AddLine(L.BIZME_TIP_LINK, 0.7, 0.7, 0.7, true)
  GameTooltip:Show()
end

-- The "FMB's best" line: hover for its tooltip, Shift-click to link it.
local function showBestTip(self)
  local id = self.r2fBest
  if not id then return end
  GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
  local item = R2F.Fmb.Item(id)
  if GameTooltip.SetItemByID then GameTooltip:SetItemByID(item and item.gameId or id) end
  GameTooltip:AddLine(L.BIZME_TIP_LINK, 0.7, 0.7, 0.7, true)
  GameTooltip:Show()
end

-- Shift-click: the item's link into chat (the game's CHATLINK modifier); Ctrl-click: the dressing room (DRESSUP).
local function modified(action, fallback)
  if IsModifiedClick then
    local ok, on = pcall(IsModifiedClick, action)
    if ok then return on and true or false end
  end
  return fallback and fallback() or false
end

--- Link (or try on) an item; true when a modifier was held and something was done.
local function itemClick(id, item)
  if not id then return false end
  local chat = modified("CHATLINK", IsShiftKeyDown)
  local dress = not chat and modified("DRESSUP", IsControlKeyDown)
  if not (chat or dress) then return false end
  local _, link = R2F.Item.Info(item and item.gameId or id)
  if not link then
    R2F.Print(L.BIZME_LINK_WAIT)
    return true
  end
  if dress then
    if DressUpItemLink then pcall(DressUpItemLink, link) end
  elseif not (ChatEdit_InsertLink and ChatEdit_InsertLink(link)) and ChatFrame_OpenChat then
    ChatFrame_OpenChat(link)
  end
  return true
end
Tab.ItemClick = itemClick

local function pin(self)
  local t = self.r2fTarget
  if not t then return end
  if R2F.InCombat() then R2F.Print(L.BIZME_PIN_COMBAT) return end
  if R2F.Nav.SetTarget(t.mapId, t.x, t.y, t.label, t.zone) then
    R2F.Print(L.NAV_SET:format(t.label or ""))
  else
    R2F.Print(L.NAV_NO_WORLD)
  end
end

local function row(i)
  if rows[i] then return rows[i] end
  local b = CreateFrame("Button", nil, content)
  b:SetSize(VIEW_W - 6, ROW_H)
  b:SetPoint("TOPLEFT", content, "TOPLEFT", 0, -(i - 1) * ROW_H)
  b:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
  local hl = b.GetHighlightTexture and b:GetHighlightTexture()
  if hl then R2F.Theme.PaintVertex(hl, "highlight") end
  b.slot = b:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  b.slot:SetPoint("TOPLEFT", 6, -6)
  b.slot:SetWidth(72)
  b.slot:SetJustifyH("LEFT")
  b.icon = b:CreateTexture(nil, "BORDER")
  b.icon:SetSize(30, 30)
  b.icon:SetPoint("TOPLEFT", 84, -10)
  local border = b:CreateTexture(nil, "OVERLAY")
  border:SetTexture("Interface\\Buttons\\UI-Quickslot2")
  border:SetSize(52, 52)
  border:SetPoint("CENTER", b.icon, "CENTER", 0, -1)
  R2F.Deco.Slot(b, b.icon, border, 30)
  b.name = b:CreateFontString(nil, "ARTWORK", "R2FBody")
  b.name:SetPoint("TOPLEFT", 126, -4)
  b.name:SetWidth(330)
  b.name:SetJustifyH("LEFT")
  b.name:SetWordWrap(false)
  b.source = b:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  b.source:SetPoint("TOPLEFT", 126, -19)
  b.source:SetWidth(330)
  b.source:SetJustifyH("LEFT")
  b.source:SetWordWrap(false)
  b.best = b:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  b.best:SetPoint("TOPLEFT", 126, -33)
  b.best:SetWidth(330)
  b.best:SetJustifyH("LEFT")
  b.best:SetWordWrap(false)
  b.chip = b:CreateFontString(nil, "ARTWORK", "R2FHeadingSmall")
  b.chip:SetPoint("TOPRIGHT", b, "TOPRIGHT", -70, -6)
  b.chip:SetWidth(90)
  b.chip:SetJustifyH("RIGHT")
  b.pin = UI.Button(b, "secondary", L.BIZME_PIN)
  b.pin:SetSize(56, 20)
  b.pin:SetPoint("TOPRIGHT", b, "TOPRIGHT", -6, -4)
  b.pin:SetScript("OnClick", pin)
  b.pin:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:AddLine(self.r2fTarget and L.BIZME_PIN_TIP or L.BIZME_PIN_NONE, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  b.pin:SetScript("OnLeave", function() GameTooltip:Hide() end)
  -- an invisible button over the "FMB's best" line (shown only when there is a best item)
  b.bestHit = CreateFrame("Button", nil, b)
  b.bestHit:SetPoint("TOPLEFT", b.best, "TOPLEFT", 0, 0)
  b.bestHit:SetSize(330, 14)
  b.bestHit:SetScript("OnEnter", showBestTip)
  b.bestHit:SetScript("OnLeave", function() GameTooltip:Hide() end)
  b.bestHit:SetScript("OnClick", function(self) itemClick(self.r2fBest, R2F.Fmb.Item(self.r2fBest or 0)) end)
  if b.RegisterForClicks then b:RegisterForClicks("LeftButtonUp") end
  b:SetScript("OnClick", function(self)
    local r = self.r2fRow
    if r then itemClick(r.id, r.item) end
  end)
  b:SetScript("OnEnter", showTip)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  rows[i] = b
  return b
end

local PAIR_FIRST = { finger2 = "finger1", trinket2 = "trinket1" }

-- exclude: the item already suggested for the paired slot (two rings or trinkets never suggest the same one).
local function fillRow(b, s, faction, exclude)
  b.slot:SetText(slotLabel(s.key))
  local r = R2F.BiZMe.Pick(s, filters, exclude)
  b.r2fRow = r
  local bestName = s.best and (itemText(s.best, R2F.Fmb.Item(s.best)))
  b.best:SetText(bestName and L.BIZME_BEST:format(bestName) or "")
  b.bestHit.r2fBest = s.best
  b.bestHit:SetShown(s.best ~= nil)
  if r then
    local text, icon = itemText(r.id, r.item)
    b.icon:SetTexture(icon)
    b.icon:SetDesaturated(r.src and r.src.unaffordable or false)
    b.name:SetText(text)
    local src = sourceText(r)
    if r.shortLived then src = L.BIZME_SHORT:format(src, r.until_) end
    b.source:SetText(src)
    local chip = (r.tier == R2F.BiZMe.TIER.ROUTE and r.src and r.src.why == "log") and "BIZME_CHIP_LOG" or CHIP[r.tier]
    b.chip:SetText(L[chip] or "")
    R2F.Theme.PaintText(b.chip, (r.tier == R2F.BiZMe.TIER.OTHER or (r.src and r.src.unaffordable)) and "dim" or "heading")
    b.r2fTarget = R2F.BiZMe.PinTarget(r, faction, R2F.Fmb.Entrance)
  else
    b.icon:SetTexture(ICON_FALLBACK)
    b.icon:SetDesaturated(true)
    b.name:SetText(s.done and L.BIZME_DONE or L.BIZME_NOTHING)
    b.source:SetText("")
    b.chip:SetText("")
    b.r2fTarget = nil
  end
  b.pin.r2fTarget = b.r2fTarget
  if b.r2fTarget then b.pin:Enable() else b.pin:Disable() end
  b:Show()
  return r
end

function Tab.Refresh()
  if not page then return end
  pending = false
  last = R2F.BiZMe.Build()
  local ok = last.status == "ok"
  scroll:SetShown(ok)
  capRow:SetShown(ok)
  local st = R2F.Library.db.settings
  for _, sl in ipairs(sliders) do
    sl:SetValue(st[sl.r2fSetting])
    sl.r2fLabel:SetText(L[sl.r2fCaption]:format(st[sl.r2fSetting]))
  end
  local pi = R2F.BiZMe.PriceInfo()
  local priceLine = pi and L[pi.stale and "BIZME_PRICES_OLD" or "BIZME_PRICES"]:format(pi.label, pi.date) or L.BIZME_PRICES_NONE
  credit:SetText(L.BIZME_CREDIT .. " " .. priceLine)
  for _, key in ipairs(FILTERS) do
    boxes[key]:SetShown(ok)
    if boxes[key].SetChecked then boxes[key]:SetChecked(filters[key]) end
  end
  if not ok then
    status:SetText(L[STATUS[last.status]] or L.BIZME_UNSUPPORTED)
    status:Show()
    headLeft:SetText(L.BIZME_HEAD)
    headRight:SetText(last.version and L.BIZME_FMB_VERSION:format(last.version) or "")
    for _, b in ipairs(rows) do b:Hide() end
    return
  end
  status:Hide()
  local ctx = last.ctx
  local spec = R2F.Fmb.SpecName(ctx.specId)
  if not spec then -- "druid-feral" -> "Feral"
    local tail = tostring(ctx.specId):match("%-(.+)$") or tostring(ctx.specId)
    spec = tail:sub(1, 1):upper() .. tail:sub(2)
  end
  local from = ctx.specSource == "chosen" and L.BIZME_SPEC_CHOSEN or L.BIZME_SPEC_TALENTS
  headLeft:SetText(L.BIZME_HEAD)
  headRight:SetText(L.BIZME_HEAD_RIGHT:format(spec, from, ctx.level, ctx.version or "?"))
  local picked = {}
  for i, s in ipairs(last.slots) do
    local first = PAIR_FIRST[s.key]
    local r = fillRow(row(i), s, ctx.faction, first and picked[first] or nil)
    picked[s.key] = r and r.id or nil
  end
  for i = #last.slots + 1, #rows do rows[i]:Hide() end
  content:SetHeight(math.max(#last.slots * ROW_H, VIEW_H))
end

-- Coalesce bursts of events (bag updates, quest log) into one refresh, only while the page shows. In combat the
-- list on screen stays as it is (a rebuild would only swap it for the "not in combat" line); PLAYER_REGEN_ENABLED
-- refreshes it after the fight.
local function request()
  if not (page and page:IsVisible()) or pending then return end
  if R2F.InCombat and R2F.InCombat() and last and last.status == "ok" then return end
  pending = true
  if C_Timer and C_Timer.After then
    C_Timer.After(0.5, function() if pending and page:IsVisible() then Tab.Refresh() else pending = false end end)
  else
    Tab.Refresh()
  end
end
Tab.Request = request

local function onWheel(self, delta)
  local max = math.max(0, content:GetHeight() - VIEW_H)
  self:SetVerticalScroll(math.max(0, math.min(max, (self:GetVerticalScroll() or 0) - delta * ROW_H)))
end

function Tab.Build(f)
  if page then return end
  page = f
  local plate = CreateFrame("Frame", nil, f)
  plate:SetPoint("TOPLEFT", 6, -4)
  plate:SetSize(VIEW_W, 32)
  R2F.Deco.Panel(plate, "hairline", 0, 0, VIEW_W, 32)
  headLeft = plate:CreateFontString(nil, "ARTWORK", "R2FHeading")
  headLeft:SetPoint("LEFT", 12, 0)
  headLeft:SetWidth(200)
  headLeft:SetJustifyH("LEFT")
  headRight = plate:CreateFontString(nil, "ARTWORK", "R2FBody")
  headRight:SetPoint("RIGHT", -12, 0)
  headRight:SetWidth(390)
  headRight:SetJustifyH("RIGHT")

  local x = 12
  for _, key in ipairs(FILTERS) do
    local box = UI.CheckButton(f, L["BIZME_FILTER_" .. key:upper()])
    box:SetPoint("TOPLEFT", f, "TOPLEFT", x, -42)
    box:SetScript("OnClick", function()
      filters[key] = not filters[key]
      Tab.Refresh()
    end)
    boxes[key] = box
    x = x + 150
  end

  scroll = UI.TryTemplate("ScrollFrame", "R2FBiZMeScroll", f, "UIPanelScrollFrameTemplate",
    function(s) return s.SetScrollChild ~= nil end) or CreateFrame("ScrollFrame", "R2FBiZMeScrollPlain", f)
  scroll:SetPoint("TOPLEFT", 6, -72)
  scroll:SetSize(VIEW_W, VIEW_H)
  content = CreateFrame("Frame", nil, scroll)
  content:SetSize(VIEW_W - 6, VIEW_H)
  scroll:SetScrollChild(content)
  scroll:EnableMouseWheel(true)
  scroll:SetScript("OnMouseWheel", onWheel)

  status = f:CreateFontString(nil, "ARTWORK", "R2FBody")
  status:SetPoint("TOPLEFT", f, "TOPLEFT", 20, -60)
  status:SetWidth(VIEW_W - 40)
  status:SetJustifyH("LEFT")
  status:Hide()

  -- Cheap AH: the two caps (R2FDB.settings.bizmeAhCap in gold, bizmeAhShare in percent of the gold you carry).
  capRow = CreateFrame("Frame", nil, f)
  capRow:SetPoint("TOPLEFT", f, "TOPLEFT", 6, -404)
  capRow:SetSize(VIEW_W, 40)
  local function slider(key, left, min, max, step, caption)
    local sl = UI.TryTemplate("Slider", nil, capRow, "OptionsSliderTemplate", function(s) return s.SetMinMaxValues ~= nil end)
      or CreateFrame("Slider", nil, capRow)
    sl:SetPoint("TOPLEFT", capRow, "TOPLEFT", left, -18)
    sl:SetSize(200, 16)
    sl:SetMinMaxValues(min, max)
    if sl.SetValueStep then sl:SetValueStep(step) end
    if sl.SetObeyStepOnDrag then sl:SetObeyStepOnDrag(true) end
    for _, part in ipairs({ "Low", "High", "Text" }) do
      local fs = sl[part] or (sl.GetName and sl:GetName() and _G[sl:GetName() .. part])
      if fs and fs.SetText then fs:SetText("") end
    end
    local label = capRow:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
    label:SetPoint("BOTTOMLEFT", sl, "TOPLEFT", 0, 2)
    label:SetWidth(260)
    label:SetJustifyH("LEFT")
    sl.r2fLabel, sl.r2fCaption, sl.r2fSetting = label, caption, key
    sl:SetScript("OnValueChanged", function(_, v)
      v = math.floor(v / step + 0.5) * step
      label:SetText(L[caption]:format(v))
      local st = R2F.Library.db.settings
      if st[key] ~= v then
        st[key] = v
        request()
      end
    end)
    UI.Slider(sl)
    sliders[#sliders + 1] = sl
    return sl
  end
  slider("bizmeAhCap", 6, 1, 100, 1, "BIZME_AH_CAP")
  slider("bizmeAhShare", 316, 5, 100, 5, "BIZME_AH_SHARE")

  credit = f:CreateFontString(nil, "ARTWORK", "R2FDimSmall")
  credit:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 10, 10)
  credit:SetWidth(VIEW_W)
  credit:SetJustifyH("LEFT")

  local ev = CreateFrame("Frame")
  for _, e in ipairs({ "PLAYER_EQUIPMENT_CHANGED", "BAG_UPDATE_DELAYED", "QUEST_LOG_UPDATE", "PLAYER_MONEY",
    "ZONE_CHANGED_NEW_AREA", "PLAYER_LEVEL_UP", "GET_ITEM_INFO_RECEIVED", "PLAYER_REGEN_ENABLED" }) do
    pcall(ev.RegisterEvent, ev, e)
  end
  ev:SetScript("OnEvent", request)
end

function Tab.Frame() return page end
function Tab.Last() return last end
function Tab.SetFilter(key, on) filters[key] = on and true or false end
