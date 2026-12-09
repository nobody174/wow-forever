-- Professions.lua: read the recipes this character knows and export them for
-- the site's Professions page.
--
-- The game only lists recipes while a profession window is open, so we read
-- the open window when the player asks (the Export button on it, /r2f profs or the
-- Home / Settings button) and keep the result per character in
-- R2FCharDB.professions[<profession name>]:
--   { rank, max, api = "trade"|"craft", ts = time(), recipes = {
--       { name, id = <crafted item id or enchant spell id>, kind = "i"|"s",
--         mats = { { id, count, name } ... } } } }
-- Read-only: nothing here calls a protected function, so it's fine in combat.
--
-- Two APIs (both checked at runtime, so a client without one just skips it):
--   trade: GetTradeSkillLine / GetNumTradeSkills / GetTradeSkillInfo /
--          GetTradeSkillItemLink / GetTradeSkillReagentInfo / ...ItemLink
--   craft: GetCraftDisplaySkillLine / GetNumCrafts / GetCraftInfo /
--          GetCraftItemLink / GetCraftReagentInfo / ...ItemLink
-- Classic Enchanting uses the craft window; if Forever moved it to the trade
-- window, the trade path reads it the same way. Collapsed headers, the search box and the
-- "Have materials" filter would hide recipes, so an export read first expands all headers
-- and clears the filter and the search (plain UI state, not protected). That changes what the
-- player sees, so it happens ONLY on that request, never when a window opens.
--
-- Export string: "R2FP1:" .. base64(text), text = lines
-- joined by "\n", fields by "\t":
--   C  <name>  <realm>  <CLASS>  <faction>  <unix time>
--   P  <profession>  <rank>  <max>  <api>
--   R  <recipe name>  <i|s><id>  <matId>:<count>,<matId>:<count>...
-- A material whose item id can't be read (item not cached) is "n:<name>:<count>".

local _, R2F = ...
local L = R2F.L

local Professions = {}
R2F.Professions = Professions

local pending = {}        -- api -> true while a re-read is scheduled

local function idFromLink(link, kind)
  if type(link) ~= "string" then return nil end
  return tonumber(link:match(kind .. ":(%d+)"))
end

-- The two APIs behind one small table, so the reader is written once.
local API = {
  trade = {
    -- (if/return, not "x and f()": "and" would keep only the first of the three values)
    line = function() if GetTradeSkillLine then return GetTradeSkillLine() end end,
    num = function() return GetNumTradeSkills and GetNumTradeSkills() or 0 end,
    info = function(i) return GetTradeSkillInfo(i) end, -- name, type, numAvailable, isExpanded
    link = function(i) return GetTradeSkillItemLink and GetTradeSkillItemLink(i) end,
    numMats = function(i) return GetTradeSkillNumReagents and GetTradeSkillNumReagents(i) or 0 end,
    mat = function(i, r) return GetTradeSkillReagentInfo(i, r) end, -- name, texture, count, have
    matLink = function(i, r) return GetTradeSkillReagentItemLink and GetTradeSkillReagentItemLink(i, r) end,
    prepare = function()
      if TradeSkillOnlyShowMakeable then pcall(TradeSkillOnlyShowMakeable, false) end
      if SetTradeSkillItemNameFilter then pcall(SetTradeSkillItemNameFilter, "") end
      if ExpandTradeSkillSubClass then pcall(ExpandTradeSkillSubClass, 0) end
    end,
  },
  craft = {
    line = function()
      if GetCraftDisplaySkillLine then return GetCraftDisplaySkillLine() end
      if GetCraftSkillLine then return GetCraftSkillLine(1) end
    end,
    num = function() return GetNumCrafts and GetNumCrafts() or 0 end,
    info = function(i) -- name, subSpellName, type, numAvailable, isExpanded
      local name, _, kind, _, expanded = GetCraftInfo(i)
      return name, kind, nil, expanded
    end,
    link = function(i) return GetCraftItemLink and GetCraftItemLink(i) end,
    numMats = function(i) return GetCraftNumReagents and GetCraftNumReagents(i) or 0 end,
    mat = function(i, r) return GetCraftReagentInfo(i, r) end, -- name, texture, count, have
    matLink = function(i, r) return GetCraftReagentItemLink and GetCraftReagentItemLink(i, r) end,
    prepare = function()
      if CraftOnlyShowMakeable then pcall(CraftOnlyShowMakeable, false) end
      if ExpandCraftSkillLine then pcall(ExpandCraftSkillLine, 0) end
    end,
  },
}

-- Read the open window. Returns the saved entry, or nil if nothing to read.
local function read(api)
  local a = API[api]
  local profName, rank, max = a.line()
  if not profName or profName == "" or profName == "UNKNOWN" then return nil end
  local recipes = {}
  for i = 1, a.num() do
    local name, kind = a.info(i)
    if name and kind ~= "header" and kind ~= "subheader" then
      local link = a.link(i)
      local itemId = idFromLink(link, "item")
      local spellId = idFromLink(link, "enchant") or idFromLink(link, "spell")
      local mats = {}
      for r = 1, a.numMats(i) do
        local mName, _, count = a.mat(i, r)
        if mName or count then
          mats[#mats + 1] = { id = idFromLink(a.matLink(i, r), "item"), count = count or 1, name = mName }
        end
      end
      recipes[#recipes + 1] = {
        name = name,
        kind = itemId and "i" or "s",
        id = itemId or spellId,
        mats = mats,
      }
    end
  end
  if #recipes == 0 then return nil end
  local entry = { rank = rank or 0, max = max or 0, api = api, ts = time(), recipes = recipes }
  R2F.Library.cdb.professions[profName] = entry
  return profName, entry
end

-- Modern profession window: newer clients drop GetNumTradeSkills & co.
-- and use C_TradeSkillUI with recipe ids (WoW Forever runs on a modern client). Recipe info and its materials come from
-- GetRecipeInfo + GetRecipeSchematic (basic reagents only), or the older
-- GetRecipeNumReagents / GetRecipeReagentInfo pair when there is no schematic.
local function readModern()
  local T = C_TradeSkillUI
  if not (T and T.GetAllRecipeIDs and T.GetRecipeInfo) then return nil end
  local profName, rank, max
  if T.GetBaseProfessionInfo then
    local info = T.GetBaseProfessionInfo()
    if type(info) == "table" then profName, rank, max = info.professionName, info.skillLevel, info.maxSkillLevel end
  end
  if (not profName or profName == "") and T.GetChildProfessionInfo then
    local info = T.GetChildProfessionInfo()
    if type(info) == "table" then
      profName, rank, max = info.parentProfessionName or info.professionName, info.skillLevel, info.maxSkillLevel
    end
  end
  if (not profName or profName == "") and T.GetTradeSkillLine then
    local _, n, r, m = T.GetTradeSkillLine()
    profName, rank, max = n, r, m
  end
  if not profName or profName == "" then return nil end
  local recipes = {}
  for _, recipeID in ipairs(T.GetAllRecipeIDs() or {}) do
    local info = T.GetRecipeInfo(recipeID)
    if type(info) == "table" and info.learned and not info.isRecraft and info.name then
      local mats, itemId = {}, nil
      local sch = T.GetRecipeSchematic and T.GetRecipeSchematic(recipeID, false)
      if type(sch) == "table" then
        itemId = sch.outputItemID
        for _, slot in ipairs(sch.reagentSlotSchematics or {}) do
          -- reagentType 1 = basic (required); 0 = optional/modifying: skipped.
          if slot.reagentType == nil or slot.reagentType == 1 then
            local first = slot.reagents and slot.reagents[1]
            if first and first.itemID then
              local nm = R2F.Item.Info(first.itemID)
              mats[#mats + 1] = { id = first.itemID, count = slot.quantityRequired or 1, name = nm }
            end
          end
        end
      elseif T.GetRecipeNumReagents then
        for r = 1, T.GetRecipeNumReagents(recipeID) or 0 do
          local mName, _, count = T.GetRecipeReagentInfo(recipeID, r)
          local link = T.GetRecipeReagentItemLink and T.GetRecipeReagentItemLink(recipeID, r)
          mats[#mats + 1] = { id = idFromLink(link, "item"), count = count or 1, name = mName }
        end
        if T.GetRecipeItemLink then itemId = idFromLink(T.GetRecipeItemLink(recipeID), "item") end
      end
      recipes[#recipes + 1] = { name = info.name, kind = itemId and "i" or "s", id = itemId or recipeID, mats = mats }
    end
  end
  if #recipes == 0 then return nil end
  local entry = { rank = rank or 0, max = max or 0, api = "modern", ts = time(), recipes = recipes }
  R2F.Library.cdb.professions[profName] = entry
  return profName, entry
end

-- Legacy first; the modern reader when the legacy one finds nothing.
local function readAny(api)
  local ok, profName, entry = pcall(read, api)
  if ok and profName then return profName, entry end
  if api == "trade" then
    ok, profName, entry = pcall(readModern)
    if ok and profName then return profName, entry end
  end
  return nil
end
Professions.ReadAny = readAny

-- Re-read shortly after the window was prepared: it refills with a burst of update events, and
-- item links can arrive a moment later. done(): called once the read has run.
local function schedule(api, announce, done)
  if pending[api] then return end
  pending[api] = true
  local run = function()
    pending[api] = nil
    local profName, entry = readAny(api)
    if done then done() end
    if profName and announce then
      local before = Professions.lastCount and Professions.lastCount[profName]
      Professions.lastCount = Professions.lastCount or {}
      if before ~= #entry.recipes then
        Professions.lastCount[profName] = #entry.recipes
        R2F.Print(L.PROF_SAVED:format(#entry.recipes, profName, entry.rank or 0))
      end
    end
  end
  if C_Timer and C_Timer.After then C_Timer.After(0.4, run) else run() end
end

-- A small "Export" button on Blizzard's profession window. Our own plain
-- button parented to their frame (no hooks, nothing secure), made once.
local buttons = {}
local function addButton(api)
  if buttons[api] then return end
  local parent = api == "craft" and _G.CraftFrame or _G.TradeSkillFrame or _G.ProfessionsFrame
  if not parent then return end
  local b = CreateFrame("Button", nil, parent, "UIPanelButtonTemplate")
  b:SetSize(70, 20)
  local close = api == "craft" and _G.CraftFrameCloseButton or _G.TradeSkillFrameCloseButton or parent.CloseButton
  if close then
    b:SetPoint("RIGHT", close, "LEFT", -2, 0)
  else
    b:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -40, -14)
  end
  b:SetText(L.PROF_BUTTON)
  b:SetFrameLevel(parent:GetFrameLevel() + 5)
  b:SetScript("OnClick", function()
    Professions.Export()   -- reads this window (after clearing its filter), then opens the copy box
  end)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:SetText(L.PROF_BUTTON_TIP, 1, 1, 1, 1, true)
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  buttons[api] = b
end

-- A profession window opened: only add our Export button. Nothing is read or changed here (the player's
-- own filter and search stay as they were).
function Professions.OnShow(api)
  pcall(addButton, api)
end

local function windowOpen(api)
  local f = api == "craft" and _G.CraftFrame or _G.TradeSkillFrame or _G.ProfessionsFrame
  return f ~= nil and f.IsShown ~= nil and f:IsShown() == true
end

-- ---------------------------------------------------------------------------
-- Export
-- ---------------------------------------------------------------------------

local function clean(s)
  return (tostring(s or ""):gsub("[\t\n\r]", " "))
end

function Professions.ExportString()
  local profs = R2F.Library.cdb.professions
  local names = {}
  for name in pairs(profs) do names[#names + 1] = name end
  if #names == 0 then return nil end
  table.sort(names)
  local lines = {}
  local function add(...) lines[#lines + 1] = table.concat({ ... }, "\t") end
  local name, realm
  if UnitFullName then name, realm = UnitFullName("player") end
  name = name or UnitName("player")
  realm = realm or (GetRealmName and GetRealmName()) or ""
  add("C", clean(name), clean(realm), select(2, UnitClass("player")) or "", UnitFactionGroup("player") or "", tostring(time()))
  for _, profName in ipairs(names) do
    local e = profs[profName]
    add("P", clean(profName), tostring(e.rank or 0), tostring(e.max or 0), e.api or "")
    for _, r in ipairs(e.recipes or {}) do
      local mats = {}
      for _, m in ipairs(r.mats or {}) do
        if m.id then
          mats[#mats + 1] = m.id .. ":" .. (m.count or 1)
        else
          mats[#mats + 1] = "n:" .. clean(m.name):gsub("[:,]", " ") .. ":" .. (m.count or 1)
        end
      end
      add("R", clean(r.name), (r.kind or "s") .. tostring(r.id or 0), table.concat(mats, ","))
    end
  end
  return "R2FP1:" .. R2F.Base64.Encode(table.concat(lines, "\n"))
end

local function showExport()
  local s = Professions.ExportString()
  if not s then
    R2F.Print(L.PROF_NONE)
    return nil
  end
  R2F.UI.ShowCopy(s, L.PROF_COPY_HINT)
  return s
end

-- Export what is saved. A profession window that is open right now is read first (this is the one place
-- its filter, search and headers are reset, so the list is complete); the copy box opens after that read.
-- Returns the string when it could be built at once, nil when the read is still to come.
function Professions.Export()
  local open = {}
  for _, api in ipairs({ "trade", "craft" }) do
    if windowOpen(api) then open[#open + 1] = api end
  end
  if #open == 0 then return showExport() end
  local left = #open
  for _, api in ipairs(open) do
    pcall(API[api].prepare)
    schedule(api, true, function()
      left = left - 1
      if left == 0 then showExport() end
    end)
  end
  return nil
end

-- /r2f profdebug: what this client offers, so a silent profession
-- window can be diagnosed from one chat paste. Read-only.
function Professions.Debug()
  local T = C_TradeSkillUI
  local function has(x) return x and "yes" or "no" end
  R2F.Print("profdebug: GetNumTradeSkills=" .. has(GetNumTradeSkills) .. ", GetNumCrafts=" .. has(GetNumCrafts) ..
    ", C_TradeSkillUI=" .. has(T) .. ", GetAllRecipeIDs=" .. has(T and T.GetAllRecipeIDs) ..
    ", GetRecipeSchematic=" .. has(T and T.GetRecipeSchematic) ..
    ", GetBaseProfessionInfo=" .. has(T and T.GetBaseProfessionInfo))
  R2F.Print("profdebug: frames TradeSkillFrame=" .. has(_G.TradeSkillFrame) .. ", CraftFrame=" .. has(_G.CraftFrame) ..
    ", ProfessionsFrame=" .. has(_G.ProfessionsFrame))
  local n1 = GetNumTradeSkills and GetNumTradeSkills() or "-"
  local n2 = GetNumCrafts and GetNumCrafts() or "-"
  local n3 = T and T.GetAllRecipeIDs and #(T.GetAllRecipeIDs() or {}) or "-"
  R2F.Print("profdebug: open window rows trade=" .. tostring(n1) .. ", craft=" .. tostring(n2) .. ", recipeIDs=" .. tostring(n3))
  local saved = {}
  for name, e in pairs(R2F.Library.cdb.professions) do
    saved[#saved + 1] = name .. " " .. #(e.recipes or {}) .. " (" .. (e.api or "?") .. ")"
  end
  R2F.Print("profdebug: saved " .. (#saved > 0 and table.concat(saved, ", ") or "none"))
end
