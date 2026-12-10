-- FmbAdapter.lua: the only file that reads ForeverMyBIS (FMB, by Emerge, MIT, forevermybis.com).
--
-- FMB sets one global, ForeverMyBis (its addon namespace). That is FMB's internal table, not a promised API, and FMB
-- updates often, so every read goes through here: a version and shape check first, every call wrapped in pcall, and
-- any surprise turns the adapter "unsupported" (the BiZMe! tab then says so) instead of raising an error.
-- Read only: nothing here writes into FMB's tables or calls anything that changes FMB's state.
-- Plan and data format: docs/plans/bizme-tab-plan.md.

local _, R2F = ...

local A = {}
R2F.Fmb = A

A.ADDON = "ForeverMyBis"
-- FMB versions whose data shape this adapter was checked against (major.minor). Add a line after checking a new one.
A.SUPPORTED = { ["0.2"] = true }

-- Source kinds in FMB's item records (it.so[i].k) -> our words.
A.KIND = { q = "quest", d = "drop", v = "vendor", c = "crafted", p = "crafted", w = "world", r = "rep",
  h = "honor", hm = "honor", rt = "recipe", rq = "recipe", rp = "recipe" }

local broken = nil -- the reason the adapter turned unsupported during this session (nil: fine so far)

local function fmb()
  local g = _G[A.ADDON]
  if type(g) == "table" then return g end
  return nil
end

local function loaded(name)
  local fn = (C_AddOns and C_AddOns.IsAddOnLoaded) or _G.IsAddOnLoaded
  if not fn then return false end
  local ok, res = pcall(fn, name)
  return ok and res and true or false
end

-- True when the addon is installed at all (enabled or not); nil when the client cannot tell.
local function installed(name)
  local fn = (C_AddOns and C_AddOns.GetAddOnInfo) or _G.GetAddOnInfo
  if not fn then return nil end
  local ok, title, _, _, _, reason = pcall(fn, name)
  if not ok then return nil end
  if reason == "MISSING" then return false end
  return title ~= nil
end

--- Pure: "0.2.75" -> "0.2" (nil when it is not a version).
function A.MajorMinor(v)
  if type(v) ~= "string" then return nil end
  return v:match("^(%d+%.%d+)")
end

--- Pure: does this table look like the FMB namespace we know? Returns true, or false and what is missing.
function A.ShapeOk(g)
  if type(g) ~= "table" then return false, "no table" end
  if type(g.meta) ~= "table" then return false, "meta" end
  for _, k in ipairs({ "items", "slots", "state", "dungeons" }) do
    if type(g[k]) ~= "table" then return false, k end
  end
  for _, k in ipairs({ "SlotEntry", "EquippedId" }) do
    if type(g[k]) ~= "function" then return false, k end
  end
  return true
end

--- "ok" | "missing" | "disabled" | "unsupported", and FMB's version (when known).
function A.Detect()
  local g = fmb()
  if not g then
    if loaded(A.ADDON) then return "unsupported", nil end
    local inst = installed(A.ADDON)
    if inst then return "disabled", nil end
    return "missing", nil
  end
  local version = (type(g.VERSION) == "string" and g.VERSION) or (type(g.meta) == "table" and g.meta.version) or nil
  if broken then return "unsupported", version end
  if not A.SUPPORTED[A.MajorMinor(version) or ""] then return "unsupported", version end
  if not A.ShapeOk(g) then return "unsupported", version end
  return "ok", version
end

function A.Ok() return (A.Detect()) == "ok" end

--- Why the adapter gave up (nil when it did not): for /r2f debug and the tests.
function A.Broken() return broken end
function A.ResetBroken() broken = nil end

-- Run fn under pcall; a failure marks the adapter unsupported for the session and returns nil.
local function guard(what, fn, ...)
  local ok, a, b = pcall(fn, ...)
  if ok then return a, b end
  broken = what .. ": " .. tostring(a)
  return nil
end

--- FMB's view of the player: { specId, specSource, classId, level, faction, version, build }, or nil.
function A.Context()
  if not A.Ok() then return nil end
  local g = fmb()
  return guard("context", function()
    local st, meta = g.state, g.meta
    if type(st.specId) ~= "string" then return nil end
    return {
      specId = st.specId, specSource = st.specSource, classId = st.classId,
      level = tonumber(st.level) or 1, faction = st.faction == "horde" and "horde" or "alliance",
      version = g.VERSION or meta.version, build = meta.build, maxLevel = tonumber(meta.maxLevel) or 60,
    }
  end)
end

--- FMB's slot keys in its own order (head, neck, ...).
function A.SlotKeys()
  if not A.Ok() then return {} end
  local g = fmb()
  return guard("slots", function()
    local out = {}
    for _, s in ipairs(g.slots) do
      if type(s) == "table" and type(s.key) == "string" then out[#out + 1] = s.key end
    end
    return out
  end) or {}
end

--- One slot as FMB shows it to the player at their level (their FMB settings applied):
--- { key, best = FMB's pick (or nil), cands = { {id = n, fit = n, rank = i}, ... } in FMB's order, worn = id or nil }.
--- atLevel (optional): FMB's list for that level instead (the carry rule looks ahead).
function A.Slot(slotKey, ctx, atLevel)
  if not A.Ok() then return nil end
  ctx = ctx or A.Context()
  if not ctx then return nil end
  local g = fmb()
  return guard("slot " .. tostring(slotKey), function()
    local level = ctx.level
    if atLevel then
      level = atLevel
    elseif type(g.MilestoneLevel) == "function" then
      level = g.MilestoneLevel("now", ctx.level) or level
    end
    local e = g.SlotEntry(ctx.specId, ctx.faction, slotKey, level)
    local out = { key = slotKey, cands = {}, worn = g.EquippedId(slotKey) }
    if type(e) ~= "table" then return out end
    out.best = type(e.p) == "number" and e.p or nil
    for i, c in ipairs(e.c or {}) do
      if type(c) == "table" and type(c[1]) == "number" then
        out.cands[#out.cands + 1] = { id = c[1], fit = tonumber(c[2]) or 0, rank = i }
      end
    end
    return out
  end)
end

local function sourceOf(rec)
  if type(rec) ~= "table" then return nil end
  local kind = A.KIND[rec.k] or "other"
  local s = { kind = kind }
  if kind == "quest" then
    s.questId, s.questLevel, s.questType, s.faction = tonumber(rec.q), tonumber(rec.lv), rec.t, rec.f
  elseif kind == "drop" then
    s.npcId = tonumber(rec.n)
  end
  return s
end

--- FMB's item record in our words, or nil:
--- { id, gameId, name, quality, itemLevel, reqLevel, bind, faction, unavailable, sources = { {kind, ...} },
---   dungeons = { names }, questLocs = { {mapId, x, y, npc, quest, faction} } }.
function A.Item(id)
  if not A.Ok() or type(id) ~= "number" then return nil end
  local g = fmb()
  return guard("item " .. tostring(id), function()
    local it = g.items[id]
    if type(it) ~= "table" then return nil end
    local out = {
      id = id, gameId = tonumber(it.bi) or id, name = it.n, quality = tonumber(it.q), itemLevel = tonumber(it.i),
      reqLevel = tonumber(it.r) or 1, bind = it.b, faction = it.f, unavailable = (it.u or it.ph) and true or false,
      sources = {}, dungeons = {}, questLocs = {},
    }
    for _, rec in ipairs(it.so or {}) do
      local s = sourceOf(rec)
      if s then out.sources[#out.sources + 1] = s end
    end
    for _, d in ipairs(it.dz or {}) do
      if type(d) == "string" then out.dungeons[#out.dungeons + 1] = d end
    end
    for _, c in ipairs(it.ql or {}) do
      if type(c) == "table" and tonumber(c.m) and tonumber(c.x) and tonumber(c.y) then
        out.questLocs[#out.questLocs + 1] = { mapId = tonumber(c.m), x = tonumber(c.x), y = tonumber(c.y),
          npc = c.l, quest = c.q, faction = c.f, zone = c.z }
      end
    end
    return out
  end)
end

--- A dungeon's entrance from FMB: { mapId, x, y, zone } (percent coordinates), or nil.
function A.Entrance(name)
  if not A.Ok() or type(name) ~= "string" then return nil end
  local g = fmb()
  return guard("entrance", function()
    local d = g.dungeons[name]
    if type(d) ~= "table" or not tonumber(d.m) then return nil end
    return { mapId = tonumber(d.m), x = tonumber(d.x), y = tonumber(d.y), zone = d.z }
  end)
end

--- True when FMB counts the item as raid gear (its own check when it has one).
function A.IsRaidGear(id)
  if not A.Ok() then return false end
  local g = fmb()
  if type(g.IsOpenRaidGear) ~= "function" then return false end
  local ok, res = pcall(g.IsOpenRaidGear, id)
  return ok and res and true or false
end

--- True when the item is in the player's bags (FMB's check, rolled suffixes included).
function A.HaveItem(id)
  if not A.Ok() then return false end
  local g = fmb()
  if type(g.HaveItem) ~= "function" then return false end
  local ok, res = pcall(g.HaveItem, id)
  return ok and res and true or false
end

--- FMB's name for a spec ("Feral"), or nil.
function A.SpecName(specId)
  if not A.Ok() then return nil end
  local g = fmb()
  local ok, name = pcall(function() local s = g.specs and g.specs[specId] return s and s.name end)
  return ok and type(name) == "string" and name or nil
end

--- FMB's own words for where an item comes from, in the game's language ("Drop: X in Sunken Temple"), or nil.
--- Text only: a failure here does not turn the adapter unsupported.
function A.SourceLine(id)
  if not A.Ok() then return nil end
  local g = fmb()
  if type(g.ItemSourceLine) ~= "function" then return nil end
  local ok, line = pcall(g.ItemSourceLine, id)
  return ok and type(line) == "string" and line or nil
end
