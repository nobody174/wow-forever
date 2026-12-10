-- BiZMe.lua: the easiest upgrade per slot, from ForeverMyBIS's picks (logic only; the tab comes in Phase 2).
--
-- FMB decides what is better (its list per slot, best first); this file only sorts what beats your worn item by how
-- easy it is to get right now. No own scores, weights or best-in-slot logic. Effort tiers:
--   0 in your bags already      1 quest on your route (in your log, or its giver is in your zone and you have not done it)
--   2 dungeon, elite or group quest      3 dungeon drop (5-man)      4 cheap AH (under both caps)
--   5 anything else you can get (world drop, vendor, crafted, other quests): shown last, greyed
-- Hidden: raid gear, reputation and honor gear, items not in Forever yet, and items above your level.
-- Inside a tier FMB's order decides. Everything reads only; nothing is written into the game or into FMB.
-- Plan: docs/plans/bizme-tab-plan.md.

local _, R2F = ...

local M = {}
R2F.BiZMe = M

M.TIER = { BAGS = 0, ROUTE = 1, GROUP_QUEST = 2, DUNGEON = 3, AH = 4, OTHER = 5 }
M.QUEST_LEVEL_SLACK = 2          -- a quest up to this many levels above you still counts as on your route
M.AH_CAP_DEFAULT = 10 * 100 * 100 -- 10 gold, in copper (the slider in Phase 4)
M.AFFORD_SHARE = 0.25            -- never suggest an AH item above this share of the gold you carry
-- Carry rule (from Mr.BiZ): an item FMB drops from its list within this many levels is "short-lived" and sorts after
-- the others of the same effort tier (never across tiers: FMB's levelling lists change every few levels, so most items
-- are short-lived and easier must still win). A quest on your route costs no trip, so it gets the short window.
M.CARRY_ROUTE = 5
M.CARRY_TRIP = 10

-- Raids in FMB's dungeon names (FMB lists raids among its dungeons).
M.RAIDS = {
  ["Molten Core"] = true, ["Onyxia's Lair"] = true, ["Blackwing Lair"] = true, ["Zul'Gurub"] = true,
  ["Ruins of Ahn'Qiraj"] = true, ["Ahn'Qiraj Temple"] = true, Naxxramas = true,
  ["Barrow Deeps"] = true, ["Hyjal Summit"] = true,
}

local PAIR = { finger1 = "finger2", finger2 = "finger1", trinket1 = "trinket2", trinket2 = "trinket1" }

local function isRaidDungeon(name) return M.RAIDS[name] == true end

--- Pure: is this item hidden from BiZMe! (raid, rep, honor, not in Forever yet)? isRaid: FMB's own raid check result.
function M.Hidden(item, isRaid)
  if not item or item.unavailable or isRaid then return true end
  for _, d in ipairs(item.dungeons or {}) do
    if isRaidDungeon(d) then return true end
  end
  for _, s in ipairs(item.sources or {}) do
    if s.kind == "rep" or s.kind == "honor" then return true end
    if s.kind == "quest" and s.questType == "r" then return true end
  end
  return false
end

--- Pure: the AH verdict for a price in copper. Returns "cheap", "unaffordable" (under the cap, over your share of
--- gold), or nil (no price, or over the cap).
function M.AhVerdict(price, ctx)
  if type(price) ~= "number" or price <= 0 then return nil end
  local cap = ctx.ahCap or M.AH_CAP_DEFAULT
  if price > cap then return nil end
  local money = ctx.money or 0
  if price > money * (ctx.affordShare or M.AFFORD_SHARE) then return "unaffordable" end
  return "cheap"
end

-- Pure: is a quest source on the player's route? ctx.questsInLog = { [questId] = true }, ctx.zoneMapId,
-- ctx.questDone(questId) -> bool.
local function questOnRoute(src, item, ctx)
  local q = src.questId
  if q and ctx.questsInLog and ctx.questsInLog[q] then return "log" end
  if q and ctx.questDone and ctx.questDone(q) then return false end
  if src.questLevel and src.questLevel > (ctx.level or 1) + M.QUEST_LEVEL_SLACK then return false end
  if not ctx.zoneMapId then return false end
  for _, loc in ipairs(item.questLocs or {}) do
    if loc.mapId == ctx.zoneMapId and (not loc.faction or not ctx.faction or loc.faction == ctx.faction) then
      return "zone"
    end
  end
  return false
end

--- Pure: the easiest tier for one item, and the source that gives it ({kind, ...}), or nil when hidden or not
--- obtainable now. ctx: level, faction, questsInLog, zoneMapId, questDone, inBags(id), price(id), money, ahCap.
function M.Tier(item, ctx, isRaid)
  if M.Hidden(item, isRaid) then return nil end
  if (item.reqLevel or 1) > (ctx.level or 1) then return nil end
  if item.faction and ctx.faction and item.faction ~= ctx.faction then return nil end
  if ctx.inBags and ctx.inBags(item.id) then return M.TIER.BAGS, { kind = "bags" } end
  local bestTier, bestSrc
  local function take(t, s)
    if not bestTier or t < bestTier then bestTier, bestSrc = t, s end
  end
  local hasDungeon = false
  for _, d in ipairs(item.dungeons or {}) do
    if not isRaidDungeon(d) then hasDungeon = true end
  end
  for _, s in ipairs(item.sources or {}) do
    if s.kind == "quest" then
      local t = s.questType
      if t == "d" or t == "e" or t == "g" then
        if not (s.questId and ctx.questDone and ctx.questDone(s.questId)) then take(M.TIER.GROUP_QUEST, s) end
      else
        local why = questOnRoute(s, item, ctx)
        if why then
          take(M.TIER.ROUTE, setmetatable({ why = why }, { __index = s }))
        elseif not (s.questId and ctx.questDone and ctx.questDone(s.questId)) then
          take(M.TIER.OTHER, s)
        end
      end
    elseif s.kind == "drop" and hasDungeon then
      take(M.TIER.DUNGEON, s)
    else
      take(M.TIER.OTHER, s)
    end
  end
  if item.bind == "boe" and ctx.price then
    local price = ctx.price(item.gameId or item.id)
    local verdict = M.AhVerdict(price, ctx)
    if verdict then take(M.TIER.AH, { kind = "ah", price = price, unaffordable = verdict == "unaffordable" }) end
  end
  return bestTier, bestSrc
end

--- Pure: rank one slot. slot = { key, best, cands = {{id, fit, rank}}, worn }; itemOf(id) -> normalized item or nil;
--- isRaid(id) -> bool; wornPair = the id worn in the paired slot (rings, trinkets).
--- Returns { key, best, worn, done = true when you wear FMB's best, rows = { {id, tier, src, rank, fit} } easiest
--- first, suggestion = rows[1] }.
function M.RankSlot(slot, ctx, itemOf, isRaid, wornPair)
  local out = { key = slot.key, best = slot.best, worn = slot.worn, rows = {} }
  if slot.best and (slot.worn == slot.best or wornPair == slot.best) then out.done = true end
  -- only what FMB ranks above the worn item counts (FMB's list is best first); not on the list: everything counts
  local wornRank
  for _, c in ipairs(slot.cands or {}) do
    if c.id == slot.worn then wornRank = c.rank; break end
  end
  for _, c in ipairs(slot.cands or {}) do
    if wornRank and c.rank >= wornRank then break end
    if c.id ~= slot.worn and c.id ~= wornPair then
      local item = itemOf(c.id)
      if item then
        local tier, src = M.Tier(item, ctx, isRaid and isRaid(c.id))
        if tier then
          out.rows[#out.rows + 1] = { id = c.id, tier = tier, src = src, rank = c.rank, fit = c.fit, name = item.name,
            item = item }
        end
      end
    end
  end
  table.sort(out.rows, function(a, b)
    if a.tier ~= b.tier then return a.tier < b.tier end
    return a.rank < b.rank
  end)
  out.suggestion = out.rows[1]
  return out
end

-- Filter groups for the tab's switches: which tiers each switch hides. Bags and "other" always show.
M.FILTER_OF = { [1] = "quest", [2] = "quest", [3] = "dungeon", [4] = "ah" }

--- Pure: the first row the filters let through (filters = { quest = bool, dungeon = bool, ah = bool }; nil = on).
--- exclude: an item id to skip (the one already suggested for the paired ring or trinket slot).
function M.Pick(slotResult, filters, exclude)
  for _, r in ipairs(slotResult.rows or {}) do
    local f = M.FILTER_OF[r.tier]
    if r.id ~= exclude and (not f or not filters or filters[f] ~= false) then return r end
  end
  return nil
end

--- Pure: the carry window for a row (levels it should stay on FMB's list to be worth the effort).
function M.CarryWindow(row)
  if row.tier == M.TIER.BAGS or row.tier == M.TIER.AH then return nil end
  if row.tier == M.TIER.ROUTE then return M.CARRY_ROUTE end
  return M.CARRY_TRIP
end

--- Pure: mark the rows FMB drops within their carry window and sort them after the rest of their tier.
--- laterCands(level) -> { [id] = true } for FMB's list at that level, or nil when unknown (then nothing is marked).
function M.ApplyCarry(result, level, maxLevel, laterCands)
  local cache = {}
  for _, r in ipairs(result.rows) do
    local win = M.CarryWindow(r)
    local at = win and math.min(level + win, maxLevel or 60)
    if at and at > level then
      if cache[at] == nil then cache[at] = laterCands(at) or false end
      local later = cache[at]
      if later and not later[r.id] then r.shortLived, r.until_ = true, at end
    end
  end
  for i, r in ipairs(result.rows) do r.order = i end
  table.sort(result.rows, function(a, b)
    if a.tier ~= b.tier then return a.tier < b.tier end
    if (a.shortLived or false) ~= (b.shortLived or false) then return not a.shortLived end
    return a.order < b.order
  end)
  result.suggestion = result.rows[1]
  return result
end

--- Pure: where Pin points for a row: { mapId, x, y, label, zone } or nil (bags, AH, world drops have no place).
--- entrance(name) -> { mapId, x, y, zone } (FMB's dungeon entrances).
function M.PinTarget(row, faction, entrance)
  local item = row and row.item
  if not item then return nil end
  local kind = row.src and row.src.kind
  if kind == "quest" then
    for _, loc in ipairs(item.questLocs or {}) do
      if not loc.faction or not faction or loc.faction == faction then
        return { mapId = loc.mapId, x = loc.x, y = loc.y, label = loc.npc or loc.quest or item.name, zone = loc.zone }
      end
    end
  end
  if kind == "quest" or kind == "drop" then
    for _, d in ipairs(item.dungeons or {}) do
      local e = not M.RAIDS[d] and entrance and entrance(d)
      if e and e.mapId and e.x and e.y then
        return { mapId = e.mapId, x = e.x, y = e.y, label = d, zone = e.zone }
      end
    end
  end
  return nil
end

-- ---------------------------------------------------------------------------------------------
-- Game side: the context from the game's getters, and the whole list through the FMB adapter.

local function questLogSet()
  local set = {}
  if not (C_QuestLog and C_QuestLog.GetNumQuestLogEntries and C_QuestLog.GetInfo) then return set end
  local ok, n = pcall(C_QuestLog.GetNumQuestLogEntries)
  if not ok or type(n) ~= "number" then return set end
  for i = 1, n do
    local okI, info = pcall(C_QuestLog.GetInfo, i)
    if okI and type(info) == "table" and not info.isHeader and type(info.questID) == "number" then
      set[info.questID] = true
    end
  end
  return set
end

local function questDone(q)
  if not (C_QuestLog and C_QuestLog.IsQuestFlaggedCompleted) then return false end
  local ok, res = pcall(C_QuestLog.IsQuestFlaggedCompleted, q)
  return ok and res == true
end

local function zoneMapId()
  if not (C_Map and C_Map.GetBestMapForUnit) then return nil end
  local ok, id = pcall(C_Map.GetBestMapForUnit, "player")
  return ok and tonumber(id) or nil
end

local function money()
  if not GetMoney then return 0 end
  local ok, m = pcall(GetMoney)
  return ok and tonumber(m) or 0
end

--- The context for ranking, from FMB's view of the player plus the game. nil when FMB is not usable.
function M.Context()
  local f = R2F.Fmb.Context()
  if not f then return nil end
  f.questsInLog, f.questDone, f.zoneMapId, f.money = questLogSet(), questDone, zoneMapId(), money()
  f.inBags = R2F.Fmb.HaveItem
  f.price = M.Price
  local st = R2F.Library and R2F.Library.db and R2F.Library.db.settings
  f.ahCap = (st and st.bizmeAhCap or 10) * 100 * 100
  f.affordShare = (st and st.bizmeAhShare or 25) / 100
  return f
end

-- Prices: PriceData.lua (generated by tools/build_bizme_prices.py from AHledger), one table per region and faction.
local REGIONS = { [1] = "us", [3] = "eu" }
M.STALE_DAYS = 30

--- Pure: "eu.alliance" from a region id (GetCurrentRegion: 1 US, 3 EU) and a faction; nil for other regions.
function M.MarketKey(regionId, faction)
  local r = REGIONS[regionId]
  if not r or (faction ~= "alliance" and faction ~= "horde") then return nil end
  return r .. "." .. faction
end

-- This player's market key ("eu.alliance"), or nil outside the US and EU regions.
local function ownKey()
  local region
  if GetCurrentRegion then
    local ok, id = pcall(GetCurrentRegion)
    region = ok and tonumber(id) or nil
  end
  local faction
  if UnitFactionGroup then
    local ok, f = pcall(UnitFactionGroup, "player")
    faction = ok and type(f) == "string" and f:lower() or nil
  end
  return M.MarketKey(region, faction)
end

local function market()
  local data = R2F.PriceData
  if type(data) ~= "table" or type(data.markets) ~= "table" then return nil end
  local key = ownKey()
  return key and data.markets[key], key
end

--- At login: keep only this player's market and let the other three go (about 0.6 MB of the 0.8 MB the table
--- takes). Kept whole when the market is unknown (another region, faction not known yet).
function M.KeepOwnMarket()
  local data = R2F.PriceData
  if type(data) ~= "table" or type(data.markets) ~= "table" then return end
  local key = ownKey()
  local m = key and data.markets[key]
  if m then data.markets = { [key] = m } end
end

--- Price in copper for a game item id in your region and faction's market, or nil.
function M.Price(id)
  local m = market()
  local p = m and type(m.p) == "table" and m.p[id]
  return type(p) == "number" and p or nil
end

--- Pure: whole days between two "YYYY-MM-DD" dates (b - a), or nil.
function M.DaysBetween(a, b)
  local function t(d)
    local y, mo, da = tostring(d):match("^(%d+)-(%d+)-(%d+)$")
    return y and time and time({ year = tonumber(y), month = tonumber(mo), day = tonumber(da), hour = 12 }) or nil
  end
  local ta, tb = t(a), t(b)
  if not (ta and tb) then return nil end
  return math.floor((tb - ta) / 86400 + 0.5)
end

--- What the price table says about itself for the tab: { label, date, stale } or nil (no table, or not your region).
function M.PriceInfo()
  local m = market()
  if not m then return nil end
  local today = date and date("%Y-%m-%d") or nil
  local age = today and M.DaysBetween(R2F.PriceData.date, today)
  return { label = m.label, date = R2F.PriceData.date, stale = age ~= nil and age > M.STALE_DAYS }
end

--- Every slot ranked: { status = "ok" | "missing" | "disabled" | "unsupported" | "combat", version, ctx, slots }.
--- Refuses in combat (FMB may build lists on first read).
function M.Build()
  local status, version = R2F.Fmb.Detect()
  if status ~= "ok" then return { status = status, version = version } end
  if R2F.InCombat and R2F.InCombat() then return { status = "combat", version = version } end
  local ctx = M.Context()
  if not ctx then return { status = "unsupported", version = version } end
  local slots, byKey = {}, {}
  for _, key in ipairs(R2F.Fmb.SlotKeys()) do
    local s = R2F.Fmb.Slot(key, ctx)
    if s then byKey[key] = s; slots[#slots + 1] = s end
  end
  local out = {}
  for _, s in ipairs(slots) do
    local pair = PAIR[s.key] and byKey[PAIR[s.key]]
    local res = M.RankSlot(s, ctx, R2F.Fmb.Item, R2F.Fmb.IsRaidGear, pair and pair.worn)
    M.ApplyCarry(res, ctx.level, ctx.maxLevel, function(at)
      local later = R2F.Fmb.Slot(s.key, ctx, at)
      if not later then return nil end
      local set = {}
      for _, c in ipairs(later.cands) do set[c.id] = true end
      return set
    end)
    out[#out + 1] = res
  end
  -- a read that failed half-way turns the adapter unsupported: show that, not a partial list
  if R2F.Fmb.Broken() then return { status = "unsupported", version = version } end
  return { status = "ok", version = version, ctx = ctx, slots = out }
end
