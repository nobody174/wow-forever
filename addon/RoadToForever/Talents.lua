-- Talents.lua: talent links.
--   * Reading: the character's talents in the site's link order, and the link
--     with its ~hash (Copy my build).
--   * Preview: a pasted link checked against the game, with a state per talent
--     (learned / now / later / not in the build / conflict) and a summary line.
--   * Learning: the engine at the end of this file.
--
-- Reading and preview are read-only: they only call the C_Traits /
-- C_SpecializationInfo readers, GetTalentTabInfo, UnitCharacterPoints and
-- GetLocale and show our own copy box, all allowed in combat, so the
-- InCombatLockdown() / RunOrQueue pattern that guards macro writes doesn't
-- apply to them.
-- Learning is the one irreversible write in the addon. The ONLY LearnTalent
-- call is learnPoint() and the ONLY C_Traits writes (PurchaseRank,
-- CommitConfig) are in purchasePoint(); every point is checked against combat
-- first, nothing learns while R2F.InCombat() is true, and the "traits" mode
-- adds a two-way read-back and switches itself off for the session on anything
-- unexpected. The free-points source (FreePointsInfo) lives here too.

local _, R2F = ...
local L = R2F.L

local Talents = {}
R2F.Talents = Talents

Talents.SITE_URL = "https://nobody174.github.io/wow-forever/talents.html#"

-- ---------------------------------------------------------------------------
-- Reading the talents: C_Traits
-- ---------------------------------------------------------------------------
-- WoW Forever runs Classic's talent trees on the modern engine's trait
-- system, so the Classic globals (GetNumTalentTabs / GetTalentInfo) don't
-- exist at all -- not even after LoadAddOn("Blizzard_TalentUI"), which
-- answers false, "MISSING" there. The chain below is the one WeakAuras
-- Forever's Private.GetTalentData uses on the same client: active spec group ->
-- combat config -> config.treeIDs -> nodes -> entry -> definition -> spell.
--
-- Every call is guarded: the config may not exist yet right after login, and
-- a missing namespace or function must mean "can't read yet" (nil), never a
-- Lua error, same as every API check in this addon.
local function call(fn, ...)
  if type(fn) ~= "function" then return nil end
  local ok, a = pcall(fn, ...)
  if ok then return a end
  return nil
end

local function spellName(id)
  if C_Spell and C_Spell.GetSpellName then
    local n = call(C_Spell.GetSpellName, id)
    if n then return n end
  end
  local n = call(GetSpellInfo, id)
  if n then return n end
  -- Not loaded yet: ask for it, so a retry a moment later can read it.
  if C_Spell and C_Spell.RequestLoadSpellData then call(C_Spell.RequestLoadSpellData, id) end
  return nil
end

-- Set while a read skipped a talent only because its spell name was not loaded yet (the usual reason for
-- "couldn't read your talents" when the tab is opened soon after login).
local namesPending = false
-- Nodes the game keeps in the tree but parks far off the grid. Seen in real dumps (addon/tests/talent_positions.json):
-- Hunter has Improved Serpent Sting at y 39300 and a second Lightning Reflexes at x 102800, Priest a second Holy
-- Specialization at y 21300. They are not talents a player can take and would break the grid, so the reader skips them.
-- A node is skipped only when it passes BOTH tests, on x or on y (all relative, because tests and maybe a client
-- scale the grid):
--   1. it is beyond FACTOR times the median coordinate. The real grid is about 1000..11000 by 2100..5800: in real
--      trees the last row is 1.7 times the median and the last column 1.9; the strays are at 6.4 (y) and 16 (x) or more.
--   2. it is detached: more than PARKED_JUMP times as far out as the farthest node kept before it. One real row or
--      column further is at most 1.3 times (2730 after 2130), so a real bottom row cannot be dropped even in a lopsided
--      tree where test 1 alone would reach it.
-- If a stray ever sat too close to be caught, the grid checks refuse the tree: "can't read", never a wrong talent.
local PARKED_FACTOR_X, PARKED_FACTOR_Y, PARKED_JUMP = 8, 3, 1.5
local parkedNodes = {}

local function spellIcon(id)
  if C_Spell and C_Spell.GetSpellTexture then
    local t = call(C_Spell.GetSpellTexture, id)
    if t then return t end
  end
  return call(GetSpellTexture, id)
end

-- Distinct values of `key` over `nodes`, sorted ascending, as value -> rank
-- (1-based). Why ranks and not arithmetic: on real data posX/posY are
-- Wowhead's col/row grid scaled by 600 with an offset, but nothing promises
-- the same scale or offset for every tree or class. Only the
-- ORDER of the distinct values is relied on, which survives any scale/offset.
local function ranks(nodes, key)
  local seen, list = {}, {}
  for _, n in ipairs(nodes) do
    local v = n[key]
    if not seen[v] then seen[v] = true; list[#list + 1] = v end
  end
  table.sort(list)
  local out = {}
  for i, v in ipairs(list) do out[v] = i end
  return out, #list
end
Talents.GridRanks = ranks   -- test hook (run_tests.py's real-data check)

-- Jitter tolerance. Blizzard's own layout data is not exactly on the grid:
-- Paladin's tree 1100 (50 nodes) has its Protection first column at BOTH 5020
-- and 5030 -- 10 units apart, where every real column step is 590-600.
-- Ranking raw values would count a fifth column and refuse the tree ("couldn't
-- read your talents"). So before ranking, values much closer together than a
-- real grid step are snapped onto one grid line.
--
-- Why relative and not a fixed number of units: ranks are used precisely
-- because nothing promises the same scale for every class and tree (a
-- threshold of, say, 100 would swallow whole columns on a grid with a step of
-- 60, and miss jitter of 300 on a step of 6000). The step is estimated from
-- the values themselves: the median of the gaps between consecutive distinct
-- values. Real steps are the large majority of gaps; jitter (too small) and
-- pane gutters (too big) are the outliers on either side, and a median
-- ignores outliers on both sides as long as they are fewer than half (the
-- UPPER median, so exactly half jitter gaps still finds the step). Then a gap
-- under SNAP_FRACTION of that step joins the current cluster. 0.2 leaves wide
-- margins both ways: the real jitter is 10 / 600 = 1.7% of a step, and a
-- real neighbouring column, even one a third of a step away, is kept apart.
-- If jitter were ever the majority of gaps, the median would be a jitter gap,
-- nothing would merge, and the column / tier count checks refuse: "can't
-- read", never a wrong mapping.
-- X jitter is seen on real data; Y is snapped the same way as a precaution.
-- Failing to snap is the safe direction: jitter is far below a step, so an
-- unsnapped value still sorts between the same neighbours (one talent per
-- cell), and the count checks refuse. Snapping two REAL lines together is the
-- dangerous one (two talents in one cell, order left to the index tiebreak),
-- which is why the fraction is small.
Talents.SNAP_FRACTION = 0.2

-- Distinct values of `key` over `nodes` -> snapped value (the cluster's
-- smallest value; only the order of the snapped values is used afterwards).
local function snapGrid(nodes, key)
  local seen, list = {}, {}
  for _, n in ipairs(nodes) do
    local v = n[key]
    if not seen[v] then seen[v] = true; list[#list + 1] = v end
  end
  table.sort(list)
  local gaps = {}
  for i = 2, #list do gaps[#gaps + 1] = list[i] - list[i - 1] end
  table.sort(gaps)
  local step = gaps[math.floor(#gaps / 2) + 1]
  local tol = step and step * Talents.SNAP_FRACTION or 0
  local out, anchor = {}, nil
  for _, v in ipairs(list) do
    -- Measured from the cluster's first value, not the previous one, so a
    -- run of small gaps can't chain distinct grid lines into one cluster.
    if anchor == nil or v - anchor >= tol then anchor = v end
    out[v] = anchor
  end
  return out
end
Talents.GridSnap = snapGrid  -- test hook

-- The largest coordinate that still belongs to the grid, from the sorted values of one axis (see PARKED_FACTOR_X).
local function gridEnd(sorted, factor)
  local median = sorted[math.ceil(#sorted / 2)]
  if median <= 0 then return math.huge end
  local last = median
  for _, v in ipairs(sorted) do
    if v > last then
      if v > factor * median and v > PARKED_JUMP * last then break end
      last = v
    end
  end
  return last
end

-- Splits off the parked nodes, remembers them, returns the rest.
local function dropParked(list)
  if #list < 3 then return list end
  local xs, ys = {}, {}
  for i, n in ipairs(list) do xs[i] = n.posX; ys[i] = n.posY end
  table.sort(xs); table.sort(ys)
  local endX, endY = gridEnd(xs, PARKED_FACTOR_X), gridEnd(ys, PARKED_FACTOR_Y)
  local keep = {}
  for _, n in ipairs(list) do
    if n.posX > endX or n.posY > endY then
      parkedNodes[#parkedNodes + 1] = { nodeID = n.nodeID, posX = n.posX, posY = n.posY, name = n.name }
    else
      keep[#keep + 1] = n
    end
  end
  return keep
end

-- Sets n[to] = the snapped value of n[from] on every node.
local function snapNodes(nodes, from, to)
  local snap = snapGrid(nodes, from)
  for _, n in ipairs(nodes) do n[to] = snap[n[from]] end
end

-- The three Classic panes (e.g. Holy / Protection / Retribution) inside ONE
-- trait tree. A class config has a single treeID (Paladin: 1100, 50 nodes),
-- i.e. all three panes in one tree; in the game's Talents window they are
-- three side-by-side column groups sharing the same rows. So the panes are
-- found by X: the two widest gaps between consecutive distinct X values
-- are the gutters between panes. Inside a pane neighbouring columns are one
-- grid step apart, so a gutter only loses to an inner gap if a pane had two
-- empty columns side by side. When the split isn't clear-cut (fewer than 3
-- distinct X values, or a tie between the 2nd and 3rd widest gap) this
-- returns nil: "can't read" is safe, a wrong split would map link digits onto
-- the wrong talents (the ~hash would catch it, but nil says it earlier).
-- Reads the snapped gridX, so the panes are cut on exactly the values
-- their columns are counted on. Jitter gaps are the smallest gaps of all, so
-- they could never be taken for a gutter either way (Paladin: gutters 2200
-- and 2260, columns 590-600, jitter 10).
local function splitPanes(nodes)
  local xs, seen = {}, {}
  for _, n in ipairs(nodes) do
    if not seen[n.gridX] then seen[n.gridX] = true; xs[#xs + 1] = n.gridX end
  end
  if #xs < 3 then return nil end
  table.sort(xs)
  local gaps = {}
  for i = 2, #xs do gaps[#gaps + 1] = { size = xs[i] - xs[i - 1], at = i } end
  table.sort(gaps, function(a, b)
    if a.size ~= b.size then return a.size > b.size end
    return a.at < b.at
  end)
  if gaps[3] and gaps[3].size >= gaps[2].size then return nil end
  local cut1, cut2 = math.min(gaps[1].at, gaps[2].at), math.max(gaps[1].at, gaps[2].at)
  local panes = { {}, {}, {} }
  for _, n in ipairs(nodes) do
    local p = 1
    if n.gridX >= xs[cut2] then p = 3 elseif n.gridX >= xs[cut1] then p = 2 end
    table.insert(panes[p], n)
  end
  return panes
end

-- One node -> one talent, or nil for an empty/placeholder node. Classic
-- talents are single-choice nodes, so the first entry is the talent (the
-- node's activeEntry wins if a node ever carries more than one).
local function readNode(configID, nodeID, order)
  local node = call(C_Traits.GetNodeInfo, configID, nodeID)
  if type(node) ~= "table" or not node.ID or node.ID == 0 then return nil end
  if type(node.posX) ~= "number" or type(node.posY) ~= "number" then return nil end
  local entryID = node.activeEntry and node.activeEntry.entryID
  if not entryID and type(node.entryIDs) == "table" then entryID = node.entryIDs[1] end
  if not entryID then return nil end
  local entry = call(C_Traits.GetEntryInfo, configID, entryID)
  local def = entry and entry.definitionID and call(C_Traits.GetDefinitionInfo, entry.definitionID)
  if type(def) ~= "table" then return nil end
  local spellID = def.spellID
  local name = def.overrideName
  if type(name) ~= "string" or name == "" then name = spellID and spellName(spellID) end
  if type(name) ~= "string" or name == "" then namesPending = true; return nil end
  -- activeRank = what's learned (WeakAuras Forever reads the same field);
  -- ranksPurchased is the older/other name for it.
  local rank = node.activeRank or node.ranksPurchased or 0
  return { name = name, icon = def.overrideIcon or (spellID and spellIcon(spellID)),
           rank = rank, maxRank = node.maxRanks or 0, posX = node.posX, posY = node.posY,
           nodeID = node.ID, entryID = entryID, spellID = spellID, configID = configID,
           order = order }
end

-- The game's talents, one list per Classic pane (in the site's tree order),
-- each sorted by tier, then column. That is the order of the site's share
-- code (one digit per talent, Wowhead's row/column order), so digit k of a
-- tree's part of a link is the k-th talent here. Ties can't happen in a real
-- tree (one talent per cell); the index tiebreak only keeps the order
-- deterministic, since table.sort is not stable.
-- Returns { { {name, icon, tier, column, rank, maxRank, index, nodeID,
-- spellID, ...}, ... } x3 } or nil when the client has no trait API, the
-- config isn't ready yet, or there are no talents.
--   tier   = rank of the node's posY among the whole tree's distinct posY
--            (rows are shared by all three panes; posY grows downwards:
--            tier 1 has the smallest posY).
--   column = rank of its posX among its own pane's distinct posX.
--            (Both after snapping near-equal values onto one grid line,
--            Blizzard's data has a few units of jitter.)
--   index  = its position in its pane, in C_Traits.GetTreeNodes order (the
--            trait API's own order, standing in for Classic's talent index).
-- The preview maps a pasted link onto exactly this list, so the export and
-- the import can never disagree about which digit is which talent.

-- The live talent config id (active spec group -> combat config), or nil.
-- Shared by the reader, the free-points source and the "traits"
-- learning mode, so all three always look at the same config.
local function liveConfigID()
  if not (C_Traits and C_SpecializationInfo) then return nil end
  local group = call(C_SpecializationInfo.GetActiveSpecGroup)
  if not group then return nil end
  return call(C_SpecializationInfo.GetCombatConfigIDForSpecGroup, group)
end

local function readTreesLive()
  parkedNodes = {}
  local configID = liveConfigID()
  if not configID then return nil end
  local config = call(C_Traits.GetConfigInfo, configID)
  if type(config) ~= "table" or type(config.treeIDs) ~= "table" or #config.treeIDs == 0 then return nil end

  local panes
  if #config.treeIDs == 1 then
    -- The usual case: all three panes in one tree.
    local nodes = {}
    for _, nodeID in ipairs(call(C_Traits.GetTreeNodes, config.treeIDs[1]) or {}) do
      local x = readNode(configID, nodeID, #nodes + 1)
      if x then nodes[#nodes + 1] = x end
    end
    nodes = dropParked(nodes)
    if #nodes == 0 then return nil end
    -- Snap X over the whole tree before the split.
    snapNodes(nodes, "posX", "gridX")
    panes = splitPanes(nodes)
  elseif #config.treeIDs == 3 then
    -- Never seen, but the other natural layout: one trait tree per pane, in
    -- the config's order. The ~hash still verifies the order on import.
    panes = {}
    for p, treeID in ipairs(config.treeIDs) do
      panes[p] = {}
      for _, nodeID in ipairs(call(C_Traits.GetTreeNodes, treeID) or {}) do
        local x = readNode(configID, nodeID, #panes[p] + 1)
        if x then table.insert(panes[p], x) end
      end
      panes[p] = dropParked(panes[p])
      -- Each tree is its own X space here, so snap per pane.
      snapNodes(panes[p], "posX", "gridX")
    end
  end
  if not panes then return nil end

  -- Rows over every pane together: the panes share their rows on screen, and
  -- a tier must mean the same thing in all three trees (the learning order
  -- runs tier by tier across all trees).
  local all = {}
  for _, pane in ipairs(panes) do
    for _, x in ipairs(pane) do all[#all + 1] = x end
  end
  if #all == 0 then return nil end
  -- Ranks are taken on the snapped values, so jitter of a few units
  -- can't pose as an extra tier or column.
  snapNodes(all, "posY", "gridY")
  local tierOf, numTiers = ranks(all, "gridY")
  -- Classic grid: 7 tiers x 4 columns. More distinct values than that means
  -- the coordinates aren't the grid we verified: refuse rather than guess.
  if numTiers > 7 then return nil end

  local trees = {}
  for p, pane in ipairs(panes) do
    local colOf, numCols = ranks(pane, "gridX")
    if numCols > 4 then return nil end
    -- index = order within this pane, in GetTreeNodes order.
    table.sort(pane, function(a, b) return a.order < b.order end)
    local list = {}
    for i, x in ipairs(pane) do
      list[i] = { name = x.name, icon = x.icon, tier = tierOf[x.gridY], column = colOf[x.gridX],
                  rank = x.rank, maxRank = x.maxRank, index = i, nodeID = x.nodeID,
                  entryID = x.entryID, spellID = x.spellID, configID = x.configID }
    end
    table.sort(list, function(a, b)
      if a.tier ~= b.tier then return a.tier < b.tier end
      if a.column ~= b.column then return a.column < b.column end
      return a.index < b.index
    end)
    trees[p] = list
  end
  return trees
end

-- ---- a read that fails only because names are not loaded yet falls back to the last good structure -------
-- The structure (names, icons, tier, column, node ids) does not change while the game build stays the same;
-- only the ranks do, and those are read fresh. Kept in memory and per character, and every node is checked against
-- the live config before it is used, so a wrong cache is dropped, never trusted.
local lastGood

local function leanCopy(trees)
  local out = {}
  for p, list in ipairs(trees) do
    out[p] = {}
    for i, x in ipairs(list) do
      out[p][i] = { name = x.name, icon = x.icon, tier = x.tier, column = x.column, maxRank = x.maxRank,
                    index = x.index, nodeID = x.nodeID, entryID = x.entryID, spellID = x.spellID }
    end
  end
  return out
end

local function buildNumber()
  if not GetBuildInfo then return "" end
  return tostring(select(2, GetBuildInfo()) or "")
end

local function remember(trees)
  if lastGood then return end
  lastGood = leanCopy(trees)
  local cdb = R2F.Library and R2F.Library.cdb
  if cdb then cdb.talentCache = { build = buildNumber(), class = select(2, UnitClass("player")), trees = lastGood } end
end

local function fromCache()
  local configID = liveConfigID()
  if not configID then return nil end
  local saved = lastGood
  if not saved then
    local cdb = R2F.Library and R2F.Library.cdb
    local c = cdb and cdb.talentCache
    if type(c) == "table" and c.build == buildNumber() and c.class == select(2, UnitClass("player"))
       and type(c.trees) == "table" then
      saved = c.trees
    end
  end
  if not saved then return nil end
  local trees = {}
  for p, list in ipairs(saved) do
    trees[p] = {}
    for i, x in ipairs(list) do
      local node = call(C_Traits.GetNodeInfo, configID, x.nodeID)
      if type(node) ~= "table" or node.ID ~= x.nodeID then return nil end
      local ok = node.activeEntry and node.activeEntry.entryID == x.entryID
      if not ok and type(node.entryIDs) == "table" then
        for _, id in ipairs(node.entryIDs) do if id == x.entryID then ok = true end end
      end
      if not ok then return nil end
      local y = {}
      for k, v in pairs(x) do y[k] = v end
      y.rank = node.activeRank or node.ranksPurchased or 0
      y.configID = configID
      trees[p][i] = y
    end
  end
  return trees
end

function Talents.ReadTrees()
  namesPending = false
  local trees = readTreesLive()
  if trees then remember(trees); return trees end
  if namesPending then return fromCache() end
  return nil
end

-- ---------------------------------------------------------------------------
-- /r2f talentcheck: the game against our own data (TalentData.lua)
-- ---------------------------------------------------------------------------
-- The game is the judge: where the live tree and TalentData.lua differ, the game is right and the data
-- (Wowhead's snapshot) is stale. Compared per cell (row, column), so a missing talent does not shift everything
-- after it: name, max rank, and the prerequisite arrows (node.visibleEdges: the node holding the edge is the
-- prerequisite, targetNode the dependent). Not compared: the points needed in the tree (the game's
-- spentAmountRequired is the points still missing, so it only equals ours on a tree with nothing spent).

-- Nodes the last read skipped because the game parks them off the grid.
function Talents.ParkedNodes() return parkedNodes end

-- Prerequisite arrows of the live trees: edges[p] = { {from = position, to = position}, ... } (positions in `trees`).
function Talents.ReadEdges(trees)
  local configID = liveConfigID()
  local edges = {}
  for p, list in ipairs(trees) do
    edges[p] = {}
    local pos = {}
    for i, x in ipairs(list) do pos[x.nodeID] = i end
    for i, x in ipairs(list) do
      local node = configID and call(C_Traits.GetNodeInfo, configID, x.nodeID)
      if type(node) == "table" and type(node.visibleEdges) == "table" then
        for _, e in ipairs(node.visibleEdges) do
          if type(e) == "table" and pos[e.targetNode] then edges[p][#edges[p] + 1] = { from = i, to = pos[e.targetNode] } end
        end
      end
    end
  end
  return edges
end

local function cellText(x) return ("%s (row %d, column %d)"):format(x.name, x.tier, x.column) end

-- Pure comparison (tested without a client). trees / edges: as ReadTrees / ReadEdges give them; data: TalentData.classes[class].
-- Returns { lines = {...difference lines...}, talents = n, edges = n }.
function Talents.CompareWithData(trees, edges, data)
  local out, lines, nTal, nEdge, reversed = {}, {}, 0, 0, {}
  -- Rows are shared by all panes; the reader counts rows (and columns per pane) by rank, so do the same with the data.
  local rowOf, rows = {}, {}
  for _, t in ipairs(data.trees or {}) do
    for _, d in ipairs(t.talents or {}) do if not rowOf[d.r] then rowOf[d.r] = true; rows[#rows + 1] = d.r end end
  end
  table.sort(rows)
  for i, r in ipairs(rows) do rowOf[r] = i end
  local function add(fmt, ...) lines[#lines + 1] = fmt:format(...) end
  for p, list in ipairs(trees) do
    local dtree = data.trees and data.trees[p]
    if not dtree then
      add(L.TC_NOTREE, p)
    else
      local gameAt, dataAt = {}, {}
      local dlist = dtree.talents or {}
      local colOf, cols = {}, {}
      for _, d in ipairs(dlist) do if not colOf[d.c] then colOf[d.c] = true; cols[#cols + 1] = d.c end end
      table.sort(cols)
      for i, c in ipairs(cols) do colOf[c] = i end
      for _, x in ipairs(list) do gameAt[x.tier .. ":" .. x.column] = x end
      for _, d in ipairs(dlist) do dataAt[rowOf[d.r] .. ":" .. colOf[d.c]] = d end
      nTal = nTal + #list
      if #list ~= #dlist then add(L.TC_COUNT, p, #list, #dlist) end
      for _, x in ipairs(list) do
        local d = dataAt[x.tier .. ":" .. x.column]
        if not d then
          add(L.TC_ONLY_GAME, p, cellText(x))
        else
          if d.n:lower() ~= x.name:lower() then add(L.TC_NAME, p, x.tier, x.column, x.name, d.n) end
          if d.m ~= x.maxRank then add(L.TC_RANK, p, x.name, x.maxRank, d.m) end
        end
      end
      for _, d in ipairs(dlist) do
        if not gameAt[rowOf[d.r] .. ":" .. colOf[d.c]] then
          add(L.TC_ONLY_DATA, p, ("%s (row %d, column %d)"):format(d.n, rowOf[d.r], colOf[d.c]))
        end
      end
      -- prerequisite arrows, by cell: "from:to"
      local live, want = {}, {}
      for _, e in ipairs(edges and edges[p] or {}) do
        local a, b = list[e.from], list[e.to]
        if a and b then live[a.tier .. ":" .. a.column .. ">" .. b.tier .. ":" .. b.column] = { a.name, b.name } end
      end
      for _, d in ipairs(dlist) do
        for _, q in ipairs(d.q or {}) do
          local a = dlist[q[1]]
          if a then want[rowOf[a.r] .. ":" .. colOf[a.c] .. ">" .. rowOf[d.r] .. ":" .. colOf[d.c]] = { a.n, d.n } end
        end
      end
      for k, v in pairs(want) do
        nEdge = nEdge + 1
        if not live[k] then add(L.TC_EDGE_MISSING, p, v[1], v[2]) end
      end
      for k, v in pairs(live) do
        if not want[k] then
          -- The exact reverse of a prerequisite we have: both talents would need the other, so it cannot be a real requirement
          -- (Forever's Hunter tree lists Bestial Wrath -> Intimidation next to Intimidation -> Bestial Wrath).
          -- A note, not a difference.
          local a, b = k:match("^(.-)>(.-)$")
          if want[b .. ">" .. a] then
            reversed[#reversed + 1] = v[1] .. " -> " .. v[2]
          else
            add(L.TC_EDGE_EXTRA, p, v[1], v[2])
          end
        end
      end
    end
  end
  table.sort(lines)
  table.sort(reversed)
  out.lines, out.talents, out.edges, out.reversed = lines, nTal, nEdge, reversed
  return out
end

-- Runs the check on the logged-in class and prints the result; keeps it in R2FDB.talentCheck[CLASS] for a bug report.
function Talents.Check()
  local trees = Talents.ReadTrees()
  if not trees then R2F.Print(L.TC_NOREAD) return end
  local classId = Talents.ClassId()
  local data = R2F.TalentData and R2F.TalentData.classes and classId and R2F.TalentData.classes[classId]
  if not data then R2F.Print(L.TC_NODATA:format(tostring(classId))) return end
  local res = Talents.CompareWithData(trees, Talents.ReadEdges(trees), data)
  local name = classId:upper()
  if #res.lines == 0 then
    R2F.Print(L.TC_OK:format(name, res.talents, res.edges))
  else
    R2F.Print(L.TC_DIFF_HEAD:format(name, #res.lines))
    for i, line in ipairs(res.lines) do
      if i > 20 then R2F.Print(L.TC_MORE:format(#res.lines - 20)) break end
      R2F.Print(line)
    end
  end
  if #res.reversed > 0 then R2F.Print(L.TC_REVERSED:format(#res.reversed, table.concat(res.reversed, ", "))) end
  local parked = {}
  for _, n in ipairs(parkedNodes) do
    parked[#parked + 1] = ("%s (x %s, y %s)"):format(n.name, tostring(n.posX), tostring(n.posY))
  end
  if #parked > 0 then R2F.Print(L.TC_PARKED:format(#parked, table.concat(parked, ", "))) end
  if type(_G.R2FDB) == "table" then
    if type(_G.R2FDB.talentCheck) ~= "table" then _G.R2FDB.talentCheck = {} end
    _G.R2FDB.talentCheck[name] = { time = time and time() or 0, build = GetBuildInfo and select(2, GetBuildInfo()) or nil,
                                   differences = res.lines, reversed = res.reversed, parked = parked, talents = res.talents,
                                   prerequisites = res.edges }
  end
end

-- The ~hash. MUST match talentcalc.js's treeHash() byte for byte:
-- djb2 over the talent names in link order ("," between talents, ";" between
-- trees), as UTF-8 bytes (WoW's Lua strings already are UTF-8 bytes), 32-bit
-- wrap, then mod 36^4 written in base36 and zero-padded to 4 characters.
-- Names in link order is the point: if the game's sorted list differs from
-- the site's anywhere, a digit would land on a different talent, and the hash
-- changes. addon/tests/run_tests.py runs both implementations on one fixture.
local B36 = "0123456789abcdefghijklmnopqrstuvwxyz"

function Talents.HashText(s)
  -- Lua 5.1 has no bit ops; h * 33 + 255 stays far below 2^53, so the
  -- double arithmetic is exact before the % 2^32 wrap (same as Library.Hash).
  local h = 5381
  for i = 1, #s do
    h = (h * 33 + s:byte(i)) % 4294967296
  end
  local v = h % 1679616   -- 36^4
  local out = ""
  for _ = 1, 4 do
    local d = v % 36
    out = B36:sub(d + 1, d + 1) .. out
    v = (v - d) / 36
  end
  return out
end

function Talents.Hash(trees)
  local parts = {}
  for t, list in ipairs(trees) do
    local names = {}
    for k, x in ipairs(list) do names[k] = x.name end
    parts[t] = table.concat(names, ",")
  end
  return Talents.HashText(table.concat(parts, ";"))
end

-- The share code exactly like talentcalc.js's code(): per tree one digit per
-- talent (current rank) in sorted order, trailing zeros removed (a tree's
-- missing trailing digits mean 0, so links stay short and match the
-- site's own output), trees joined with "-", trailing "-" removed (empty
-- trailing trees), e.g. "--05" -> "--05", "05--" -> "05", "" for no points.
function Talents.Encode(trees)
  local parts = {}
  for t, list in ipairs(trees) do
    local digits = {}
    for k, x in ipairs(list) do digits[k] = tostring(x.rank) end
    parts[t] = (table.concat(digits):gsub("0+$", ""))
  end
  return (table.concat(parts, "-"):gsub("%-+$", ""))
end

-- The site's class id: the English class token in lower case ("warrior"),
-- the same ids as talentcalc.js's CLASSES.
function Talents.ClassId()
  local _, token = UnitClass("player")
  return token and token:lower() or nil
end

-- "<class>/<code>~<hash>", always with the "/" and the hash, even with no
-- points ("warrior/~<hash>"): the same shape as talentcalc.js's link().
function Talents.LinkBody(classId, trees)
  return classId .. "/" .. Talents.Encode(trees) .. "~" .. Talents.Hash(trees)
end

-- The full link for the character's current talents, or nil if they can't
-- be read (no talent API / tabs not loaded yet).
function Talents.MyBuildLink()
  local trees, classId = Talents.ReadTrees(), Talents.ClassId()
  if not trees or not classId then return nil end
  return Talents.SITE_URL .. Talents.LinkBody(classId, trees)
end

-- Copy my build: the link in our copy box, text selected. Read-only,
-- so it works in combat too (see the header). Returns the link or nil.
function Talents.CopyMyBuild()
  local link = Talents.MyBuildLink()
  if not link then
    R2F.Print(L.TALENT_READ_FAILED)
    return nil
  end
  R2F.UI.ShowCopy(link, L.TALENT_COPY_HINT)
  return link
end

-- ===========================================================================
-- Reading a pasted link and the preview
-- ===========================================================================

-- talentcalc.js's CLASSES ids. A word before "/" that isn't one of these is
-- not a talent link (it's e.g. the "io" of "github.io/..." in a mangled paste).
local CLASS_IDS = { warrior = true, paladin = true, hunter = true, rogue = true, priest = true,
                    shaman = true, mage = true, warlock = true, druid = true }

-- "warrior" -> "Warrior". English on purpose: every message around it is
-- English ("This is a Paladin build. You're playing a Warrior."), and a
-- localized class name would mix two languages.
function Talents.ClassName(id)
  return id:sub(1, 1):upper() .. id:sub(2)
end

-- Accepts four forms: a full URL, "talents.html#warrior/...", "#warrior/..."
-- and bare "warrior/...". Everything up to the last "#" is dropped first: on a
-- full URL the pattern alone would happily match "io/" in "github.io/". Then
-- the link pattern, anchored so trailing junk
-- isn't silently ignored. Surrounding spaces, quotes and Discord's <...> are
-- trimmed. Case is ignored (class ids and the base36 hash are lower case).
-- Returns { class, code, hash (nil = old link without one), codes = {per
-- tree digit string} } or nil if it isn't a talent link.
function Talents.ParseLink(text)
  if type(text) ~= "string" then return nil end
  local s = text:gsub("^[%s<\"']+", ""):gsub("[%s>\"']+$", ""):lower()
  s = s:match("#([^#]*)$") or s
  local cls, code, tail = s:match("^(%a+)/([%d%-]*)(~?%w*)$")
  if not cls or not CLASS_IDS[cls] then return nil end
  -- "warrior/32a": the pattern's optional "~" lets letters follow the digits
  -- directly; that's not a link we made, so refuse it rather than guess.
  if tail ~= "" and tail:sub(1, 1) ~= "~" then return nil end
  local hash = tail:sub(2)
  -- A bare trailing "~" (no check after it) reads like the site does: no hash.
  if hash == "" then hash = nil end
  local codes = {}
  for part in (code .. "-"):gmatch("([^%-]*)%-") do codes[#codes + 1] = part end
  return { class = cls, code = code, hash = hash, codes = codes }
end

-- English client? The ~hash is over talent NAMES, and a non-English client
-- returns translated names, so its hash can never equal the site's.
-- No GetLocale at all: assume English, i.e. keep the strict check.
function Talents.IsEnglishClient()
  if not GetLocale then return true end
  local loc = GetLocale()
  return loc == nil or loc == "enUS" or loc == "enGB"
end

-- ---------------------------------------------------------------------------
-- Unspent talent points: the ONE place the addon finds
-- them. The Talents tab, the learning engine, Home and the minimap tooltip
-- (Minimap.FreeTalentPoints) all come through here.
-- ---------------------------------------------------------------------------
-- Why C_Traits first: on WoW Forever the talents themselves live in a trait
-- config, and Blizzard's window can show "Unspent Talents: 17" while
-- UnitCharacterPoints says 0. In retail's trait
-- system (the API family Forever's client carries) unspent points are a trait
-- CURRENCY of the tree: C_Traits.GetTreeCurrencyInfo(configID, treeID,
-- excludeStagedChanges) returns a list of { traitCurrencyID, quantity,
-- maxQuantity, spent }, and quantity is what's left to spend.
--   Note: C_Traits.GetTraitCurrencyInfo is NOT the amount in retail: it
--   takes a traitCurrencyID and describes the currency
--   (flags, type, icon). So it isn't used here.
-- excludeStagedChanges = true: the rest of the addon reads activeRank, the
-- APPLIED rank, so the free points must be the applied ones too, not
-- "what's left after the changes sitting un-applied in Blizzard's window".
-- The retail signature is assumed for Forever's client; every step is
-- guarded, and anything odd gives "unknown", never a guess.
-- excludeStaged: true for the applied amount (everything here); false only
-- to see how many points are staged (stagedPoints).
local function traitFreePoints(configID, excludeStaged)
  if not (C_Traits and type(C_Traits.GetTreeCurrencyInfo) == "function") then return nil end
  local config = call(C_Traits.GetConfigInfo, configID)
  if type(config) ~= "table" or type(config.treeIDs) ~= "table" or #config.treeIDs == 0 then return nil end
  -- Per currency id, so a pool shared by several trees (the one-tree-per-pane
  -- layout) is counted once, not once per tree.
  local byCurrency, n = {}, 0
  for _, treeID in ipairs(config.treeIDs) do
    local list = call(C_Traits.GetTreeCurrencyInfo, configID, treeID, excludeStaged)
    if type(list) ~= "table" then return nil end
    for _, c in ipairs(list) do
      local q = type(c) == "table" and c.quantity
      if type(q) ~= "number" or q < 0 then return nil end
      local id = c.traitCurrencyID or ("tree" .. treeID)
      if byCurrency[id] == nil then n = n + 1 end
      byCurrency[id] = q
    end
  end
  -- Retail's class trees have two currencies (class and spec points); which
  -- one a Classic pane would spend from is unknown. One currency, or several
  -- that agree, is a clear answer; anything else is "unknown".
  local value
  for _, q in pairs(byCurrency) do
    if value ~= nil and q ~= value then return nil end
    value = q
  end
  if n == 0 then return nil end
  return value
end

-- The level at which `points` talent points are reached (0 for no points). Talent
-- points start at level 10; the Talented legacy perk (5 ranks) starts them
-- 5 levels earlier, so the same build is reached sooner. The game gives the real
-- points either way: this only labels a build with the level it needs.
Talents.PERK_POINTS = 5
function Talents.LevelFor(points, perk)
  if type(points) ~= "number" or points <= 0 then return 0 end
  return points + 9 - (perk and Talents.PERK_POINTS or 0)
end

-- n, source: n = unspent points, or nil when the client gives no usable
-- answer ("unknown" is not "zero": the summary says so and Learn stays off).
-- source = "traits" | "classic".
function Talents.FreePointsInfo()
  local configID = liveConfigID()
  if configID then
    local n = traitFreePoints(configID, true)
    if n then return n, "traits" end
  end
  -- Classic's call, unchanged in meaning (first return = unspent points).
  if type(UnitCharacterPoints) == "function" then
    local ok, n = pcall(UnitCharacterPoints, "player")
    if ok and type(n) == "number" then
      -- On a client whose talents are a trait config (configID found) this
      -- legacy call can read 0 next to 17 real points. A positive
      -- answer is still believable; a 0 there could be that bug, so it's
      -- "unknown" rather than a confident "no points".
      if configID and n <= 0 then return nil end
      return math.max(n, 0), "classic"
    end
  end
  return nil
end

-- The number, for code that only compares it (unknown counts as 0, which
-- is the safe side: nothing is learned with 0 free points).
function Talents.FreePoints()
  return (Talents.FreePointsInfo()) or 0
end

-- Tree names per class in in-game tab order: the same names and order as
-- talentcalc.js CLASSES (run_tests.py compares them), because WoW Forever's
-- C_Traits gives no tree names. Keyed by class token.
Talents.TREE_NAMES = {
  PRIEST = { "Discipline", "Holy", "Shadow" },
  WARLOCK = { "Affliction", "Demonology", "Destruction" },
  MAGE = { "Arcane", "Fire", "Frost" },
  ROGUE = { "Assassination", "Combat", "Subtlety" },
  DRUID = { "Balance", "Feral Combat", "Restoration" },
  SHAMAN = { "Elemental", "Enhancement", "Restoration" },
  HUNTER = { "Beast Mastery", "Marksmanship", "Survival" },
  PALADIN = { "Holy", "Protection", "Retribution" },
  WARRIOR = { "Arms", "Fury", "Protection" },
}

-- Tree names for the mini-tree headers. GetTalentTabInfo's returns differ by
-- client generation (so the link mapping never uses it): Classic-era clients
-- return name first, newer ones id (a number) then name. Take whichever is
-- the first string; without one (missing API, error, odd shape, or WoW
-- Forever's C_Traits client) use our own list for `class` (default: the
-- player's), and only for an unknown class fall back to "Tree 1" etc. Only
-- the header text depends on this, never the mapping.
function Talents.TreeName(tab, class)
  if GetTalentTabInfo then
    local ok, a, b = pcall(GetTalentTabInfo, tab)
    if ok then
      if type(a) == "string" and a ~= "" then return a end
      if type(b) == "string" and b ~= "" then return b end
    end
  end
  class = class or R2F.playerClass or (UnitClass and select(2, UnitClass("player")))
  local names = class and Talents.TREE_NAMES[class]
  if names and names[tab] then return names[tab] end
  return L.TALENT_TREE_N:format(tab)
end

-- The order points would be learned in: tier 1 of all trees, then
-- tier 2, ...; within a tier tree order, then column. With fewer free points
-- than the build needs this fills from the top, which always satisfies the
-- 5-points-per-tier rule and prerequisites (they sit higher up). The preview
-- uses it to say which points come "now" and which "later"; learning follows it.
function Talents.LearnOrder(plan)
  local list = {}
  for _, tree in ipairs(plan.trees) do
    for _, e in ipairs(tree.talents) do
      if (e.add or 0) > 0 then list[#list + 1] = e end
    end
  end
  table.sort(list, function(a, b)
    if a.tier ~= b.tier then return a.tier < b.tier end
    if a.tab ~= b.tab then return a.tab < b.tab end
    if a.column ~= b.column then return a.column < b.column end
    return a.index < b.index
  end)
  return list
end

-- The points still to learn, one plan entry per point, in the order to take them: Wowhead's order when its guide
-- has one for exactly this build, else Talents.LearnOrder. The guide's order stays legal for a half-learned build:
-- at every step you have at least the points that come before it in the order.
function Talents.LearnList(plan)
  local codes = {}
  for t, tree in ipairs(plan.trees) do
    local d = {}
    for k, e in ipairs(tree.talents) do d[k] = tostring(e.planned or 0) end
    codes[t] = (table.concat(d):gsub("0+$", ""))
  end
  local code = (table.concat(codes, "-"):gsub("%-+$", ""))
  local list, need = {}, 0
  for _, e in ipairs(Talents.LearnOrder(plan)) do need = need + e.add end
  local guide = R2F.TalentCalc and R2F.TalentCalc.GuideOrder(code)
  if guide then
    local seen = {}
    for _, p in ipairs(guide) do
      local e = plan.trees[p[1]] and plan.trees[p[1]].talents[p[2]]
      if e then
        seen[e] = (seen[e] or 0) + 1
        if seen[e] > e.rank and seen[e] <= e.rank + (e.add or 0) then list[#list + 1] = e end
      end
    end
    if #list == need then return list end
    list = {}
  end
  for _, e in ipairs(Talents.LearnOrder(plan)) do
    for _ = 1, e.add do list[#list + 1] = e end
  end
  return list
end

local function points(n)
  return n == 1 and L.TALENT_POINT_ONE or L.TALENT_POINTS:format(n)
end

-- The summary line for a plan. Returns text, kind:
--   "conflict" (red, Learn stays disabled), "nopoints", "done", "empty",
--   "all", "partial". Link problems (over max rank, no such talent) come
--   before "you have points this build doesn't use": a trainer reset can't
--   fix a bad link, so that's the more useful thing to say first.
local function conflictText(c)
  local e = c.talent
  if c.kind == "overmax" then
    return L.TALENT_CONFLICT_OVERMAX:format(points(e.planned), e.name, e.maxRank)
  elseif c.kind == "nospot" then
    return L.TALENT_CONFLICT_NOSPOT:format(c.treeName)
  elseif c.kind == "notree" then
    return L.TALENT_CONFLICT_NOTREE
  elseif e.planned == 0 then
    return L.TALENT_CONFLICT_UNUSED:format(points(e.rank), e.name)
  end
  return L.TALENT_CONFLICT_FEWER:format(points(e.rank), e.name, e.planned)
end

function Talents.Summary(plan)
  local first = plan.conflicts[1]
  if first then return conflictText(first), "conflict" end
  if plan.total == 0 then return L.TALENT_SUMMARY_EMPTY, "empty" end
  if plan.need == 0 then return L.TALENT_SUMMARY_DONE, "done" end
  if plan.free <= 0 then
    -- "couldn't read" is not "you have none"; say which one it is.
    if plan.freeKnown == false then return L.TALENT_SUMMARY_POINTS_UNKNOWN, "nopoints" end
    return L.TALENT_SUMMARY_NO_POINTS, "nopoints"
  end
  -- The plain wording when none of the build is learned yet (the normal
  -- case). When part of it already is (a half-learned build
  -- after leveling), "uses 21 points ... All 21 will be learned" would be
  -- wrong, so the head says how many are already learned.
  local head = plan.have > 0 and L.TALENT_USES_HAVE:format(points(plan.total), plan.have)
    or L.TALENT_USES:format(points(plan.total))
  if plan.need <= plan.free then
    local tail = plan.need == 1 and L.TALENT_WILL_ONE or L.TALENT_WILL_ALL:format(plan.need)
    return head .. " " .. L.TALENT_FREE:format(plan.free) .. " " .. tail, "all"
  end
  return head .. " " .. L.TALENT_FREE_PART:format(plan.free, plan.learnNow, plan.learnLater), "partial"
end

-- Maps a link's digits onto the game's trees and works out every talent's
-- preview state. Takes the game state as arguments (the only API it calls is
-- the read-only GetTalentTabInfo, for header names), so the tests can feed it
-- any state.
--   trees = ReadTrees() output, codes = ParseLink(...).codes (or {} = "no
--   build": everything you have counts as kept), free = unspent points, or
--   nil = couldn't be read (planned as 0, so nothing is learnable,
--   and plan.freeKnown = false makes the summary say why).
-- Per talent (on the ReadTrees entry's copy): planned, add (points to learn),
-- now / later (of add), state:
--   "learned"  you have it and the build wants exactly that (rank shown)
--   "now"      the build wants more and some of it fits in your free points
--   "later"    the build wants more, but no free points are left for it yet
--   "off"      not in the build, no points in it
--   "conflict" you have more points than the build wants (red, blocks Learn)
--   "overmax"  the link asks for more than the talent's max rank (red)
-- Conflicts still get a preview (the trees show WHERE the problem is, which
-- is what the player needs to fix it); they only block learning.
function Talents.Plan(trees, codes, free)
  local plan = { trees = {}, conflicts = {}, total = 0, have = 0, need = 0,
                 free = math.max(tonumber(free) or 0, 0), freeKnown = tonumber(free) ~= nil }
  local linkProblems, unused = {}, {}
  for t, list in ipairs(trees) do
    local code = codes[t] or ""
    local tree = { name = Talents.TreeName(t), talents = {}, current = 0, planned = 0 }
    for k, x in ipairs(list) do
      -- Digit k = planned rank of the k-th talent in tier/column order.
      -- Missing trailing digits = 0: the site strips trailing zeros from every
      -- tree (and drops empty trailing trees), so a short code is normal.
      local planned = tonumber(code:sub(k, k)) or 0
      local e = { name = x.name, icon = x.icon, tier = x.tier, column = x.column, rank = x.rank,
                  maxRank = x.maxRank, index = x.index, pos = k, nodeID = x.nodeID, spellID = x.spellID,
                  tab = t, planned = planned,
                  add = 0, now = 0, later = 0 }
      tree.current = tree.current + x.rank
      tree.planned = tree.planned + planned
      plan.total = plan.total + planned
      if planned > x.maxRank then
        -- The hash covers names only, so a matching hash can't vouch
        -- for max ranks: this check runs on every link.
        e.state = "overmax"
        linkProblems[#linkProblems + 1] = { kind = "overmax", talent = e }
      elseif x.rank > planned then
        e.state = "conflict"
        unused[#unused + 1] = { kind = "unused", talent = e }
      else
        e.add = planned - x.rank
        plan.have = plan.have + x.rank
        plan.need = plan.need + e.add
      end
      tree.talents[k] = e
    end
    -- Points for a position past the tree's last talent: the link was made
    -- for a tree with more talents than the game's. Zeros there are harmless.
    if code:sub(#list + 1):find("[1-9]") then
      linkProblems[#linkProblems + 1] = { kind = "nospot", tab = t, treeName = tree.name }
    end
    plan.trees[t] = tree
  end
  -- A whole tree more than the class has, with points in it.
  for t = #trees + 1, #codes do
    if codes[t]:find("[1-9]") then
      linkProblems[#linkProblems + 1] = { kind = "notree", tab = t }
      break
    end
  end
  for _, c in ipairs(linkProblems) do plan.conflicts[#plan.conflicts + 1] = c end
  for _, c in ipairs(unused) do plan.conflicts[#plan.conflicts + 1] = c end

  -- Now / later: hand out the free points in learning order.
  local list = Talents.LearnList(plan)
  plan.learnNow = math.min(plan.free, #list)
  for _, e in ipairs(list) do e.now, e.later = 0, e.add end
  for i = 1, plan.learnNow do
    local e = list[i]
    e.now, e.later = e.now + 1, e.later - 1
  end
  plan.learnLater = plan.need - plan.learnNow
  for _, tree in ipairs(plan.trees) do
    for _, e in ipairs(tree.talents) do
      if not e.state then
        if e.add == 0 then
          e.state = e.rank > 0 and "learned" or "off"
        else
          e.state = e.now > 0 and "now" or "later"
        end
      end
    end
  end
  plan.summary, plan.kind = Talents.Summary(plan)
  -- The Learn button is enabled from exactly this (plus "not in combat,
  -- not already learning"), so a plan with ANY conflict can never be learned.
  plan.learnable = #plan.conflicts == 0 and plan.need > 0 and plan.free > 0
  return plan
end

-- The character's own trees with no build applied (what the Talents tab shows
-- before a preview, after Cancel, and behind a stop message).
function Talents.CurrentPlan()
  local trees = Talents.ReadTrees()
  if not trees then return nil end
  local codes = {}
  for t, list in ipairs(trees) do
    local d = {}
    for k, x in ipairs(list) do d[k] = tostring(x.rank) end
    codes[t] = table.concat(d)
  end
  return Talents.Plan(trees, codes, (Talents.FreePointsInfo()))
end

-- ===========================================================================
-- Loadouts and sharing (the sandbox itself lives in TalentCalc.lua / UI/TalentPanel.lua)
-- ===========================================================================

-- ---- Loadouts (R2FDB.loadouts, account-wide, each remembers its class) -------------------------
-- { id, name, class, body = "class/code~hash", by = nil (mine) | sender name, ts }

local MAX_LOADOUTS, MAX_SHARED = 60, 30

local function cleanName(name)
  name = tostring(name or ""):gsub("[%c|]", ""):gsub("^%s+", ""):gsub("%s+$", "")
  return name:sub(1, 24)
end

function Talents.Loadouts(classId)
  local out = {}
  for _, l in ipairs(R2F.Library.db.loadouts) do
    if l.class == classId then out[#out + 1] = l end
  end
  return out
end

function Talents.SaveLoadout(name, text, by)
  name = cleanName(name)
  local link = Talents.ParseLink(text)
  if name == "" or not link then return nil end
  local list = R2F.Library.db.loadouts
  local body = link.class .. "/" .. link.code .. (link.hash and ("~" .. link.hash) or "")
  for _, l in ipairs(list) do
    if l.name == name and l.class == link.class and l.by == by then
      l.body, l.ts = body, time()
      return l
    end
  end
  local mine, shared = 0, 0
  for _, l in ipairs(list) do if l.by then shared = shared + 1 else mine = mine + 1 end end
  if (by and shared >= MAX_SHARED) or (not by and mine >= MAX_LOADOUTS) then return nil, "full" end
  local db = R2F.Library.db
  db.loadoutSeq = (db.loadoutSeq or #list) + 1      -- a counter, so an id is never reused after a delete
  local l = { id = tostring(time()) .. "-" .. tostring(db.loadoutSeq), name = name, class = link.class, body = body,
              by = by, ts = time() }
  list[#list + 1] = l
  return l
end

function Talents.DeleteLoadout(id)
  local list = R2F.Library.db.loadouts
  for i, l in ipairs(list) do
    if l.id == id then table.remove(list, i); return true end
  end
end

-- ---- Sharing over the addon channel -------------------------------------------------------------
-- "L<tab>name<tab>link body" to PARTY / RAID / GUILD. What arrives is saved as a loadout marked with the
-- sender, never applied. Everything received is validated like a pasted link.
Talents.PREFIX = "R2FT"
Talents.CHANNELS = { "PARTY", "RAID", "GUILD" }

function Talents.RegisterShare()
  if C_ChatInfo and C_ChatInfo.RegisterAddonMessagePrefix then
    pcall(C_ChatInfo.RegisterAddonMessagePrefix, Talents.PREFIX)
  end
end

function Talents.ShareLoadout(loadout, channel)
  local send = C_ChatInfo and C_ChatInfo.SendAddonMessage
  if not send then return false end
  local msg = "L\t" .. cleanName(loadout.name) .. "\t" .. loadout.body
  if #msg > 250 then return false end
  return pcall(send, Talents.PREFIX, msg, channel) and true or false
end

-- CHAT_MSG_ADDON(prefix, message, channel, sender)
function Talents.OnAddonMessage(prefix, msg, _, sender)
  if prefix ~= Talents.PREFIX or type(msg) ~= "string" or type(sender) ~= "string" then return end
  local me = UnitName and UnitName("player")
  local short = sender:match("^([^-]+)") or sender
  if short == me then return end
  local kind, name, body = msg:match("^(L)\t([^\t]*)\t([^\t]*)$")
  if not kind or not Talents.ParseLink(body) then return end
  name = cleanName(name)
  if name == "" then return end
  local saved = Talents.SaveLoadout(name, body, short)
  if saved then R2F.Print(L.TALENT_SHARE_GOT:format(short, name)) end
  if R2F.TalentPanel and R2F.TalentPanel.RequestRefresh then R2F.TalentPanel.RequestRefresh() end
end

-- The next point of the build you last put on the board on this character (the Talents tab saves it as
-- cdb.followLink): { name, icon, rank, maxRank, point, level }. Otherwise nil and why: "none" (no build followed, or
-- not one for this class), "unreadable" (the game gives no talents yet), "differs" (you have points the build does
-- not want, so there is no honest next point), "complete" (every point of it is spent).
function Talents.NextPoint()
  local c = R2F.Library.cdb
  local link = c and c.followLink
  if not link then return nil, "none" end
  local parsed = Talents.ParseLink(link)
  if not parsed or parsed.class ~= Talents.ClassId() then return nil, "none" end
  local res = Talents.Preview(link)
  if not (res and res.plan and not res.error) then return nil, Talents.ReadTrees() and "none" or "unreadable" end
  for _, conflict in ipairs(res.plan.conflicts) do
    if conflict.kind == "unused" then return nil, "differs" end
  end
  local calc = R2F.TalentCalc.FromCode(parsed.class, parsed.code)
  if not calc then return nil, "none" end
  local name, i, t, k = R2F.TalentCalc.NextPoint(calc, res.plan.trees)
  if not name then return nil, "complete" end
  local data = R2F.TalentCalc.Trees(calc.class)[t].talents[k]
  local live = res.plan.trees[t] and res.plan.trees[t].talents[k]
  return { name = name, point = i, icon = data.i, rank = live and live.current or 0, maxRank = data.m,
           level = Talents.LevelFor(i, R2F.Library.db.settings.talented == true) }
end

-- "Next talent point: X (point n, level L)" for chat and the minimap tooltip; nil when there is none.
function Talents.NextPointLine()
  local np = Talents.NextPoint()
  if not np then return nil end
  return L.TALENT_NEXT_HOME:format(np.name, np.point, np.level)
end

-- Preview: text -> result.
--   { error = text }               stop: nothing to preview (red). Bad link,
--                                  wrong class, talents unreadable, or a hash
--                                  that doesn't match.
--   { plan = Plan(...), caution }  preview; caution = the yellow line for a
--                                  link that couldn't be checked (no hash, or
--                                  a non-English client), else nil.
-- Read-only, so no combat check: it parses a string and reads talent
-- info, both allowed in combat, and calls nothing protected.
function Talents.Preview(text)
  local link = Talents.ParseLink(text)
  if not link then return { error = L.TALENT_BAD_LINK } end
  local mine = Talents.ClassId()
  if not mine then return { error = L.TALENT_READ_FAILED_TAB, link = link } end
  if link.class ~= mine then
    return { error = L.TALENT_WRONG_CLASS:format(Talents.ClassName(link.class), Talents.ClassName(mine)),
             link = link }
  end
  local trees = Talents.ReadTrees()
  if not trees then return { error = L.TALENT_READ_FAILED_TAB, link = link } end
  local caution
  if not link.hash then
    -- Old link without a hash: allowed, with a yellow caution line. The
    -- sanity checks in Plan still run.
    caution = L.TALENT_NO_HASH
  elseif link.hash ~= Talents.Hash(trees) then
    if Talents.IsEnglishClient() then
      -- Different trees -> stop, no preview, no plan. A digit can't be
      -- trusted to mean the same talent here as on the site.
      return { error = L.TALENT_HASH_MISMATCH, link = link }
    end
    -- Non-English client: the names are translated, so the hash can't match
    -- even when the trees are identical. Refusing would lock every
    -- non-English player out for good, so this is treated exactly like an
    -- old link without a hash: can't check, say so, sanity checks
    -- still apply.
    caution = L.TALENT_HASH_LOCALE
  end
  return { plan = Talents.Plan(trees, link.codes, (Talents.FreePointsInfo())), caution = caution, link = link }
end

-- ===========================================================================
-- Learning
-- ===========================================================================
--
-- Why a state machine and not a loop: the game confirms a point
-- asynchronously (the server answers, then CHARACTER_POINTS_CHANGED fires),
-- so "learn 21 points" is 21 round trips. A loop calling LearnTalent 21 times
-- in one go would send points whose tier requirement depends on points the
-- server hasn't confirmed yet, and could notice neither a refused point nor
-- combat starting halfway. So: one point, wait for the answer, re-check the
-- live game, next point. Everything a run needs is in `run`, so it can stop
-- at any moment (combat, a refused point, the Stop button) and continue from
-- the same place when Learn talents is clicked again.
--
-- `run` lives for this session only (a file local, not SavedVariables): after
-- a /reload the remembered link (lastTalentLink) previews what's left and a
-- new Learn click asks again. Resuming from saved data, possibly days later,
-- would act on a confirmation the player gave in another situation.

Talents.LEARN_TIMEOUT = 0.5   -- how long to wait for the server's answer
-- "traits" mode: one point there is a purchase AND a commit, and the
-- commit is a server round trip (Blizzard's own window shows an "applying"
-- wait for it). A too-short wait only turns into a stop + learning off (safe,
-- but annoying), so it gets more room than Classic's single LearnTalent.
Talents.TRAITS_TIMEOUT = 2
Talents.POLL = 0.1            -- how often a waiting point is looked for (see stepSend)

local run            -- the current / last run (see Talents.StartLearn)
-- worked: LearnTalent has landed a point this session (so addons may use it).
-- blocked: it was refused with no other explanation before ever working, so
-- this client probably blocks it for addons -> mode "none".
-- traitsWorked / traitsBlocked: the same two facts for the "traits" mode
-- (C_Traits.PurchaseRank). Kept apart so one write path's trouble
-- never says anything about the other. traitsBlocked, unlike blocked, is never
-- cleared by a late success: anything unexpected in that mode means mode "none"
-- for the rest of the session (a /reload tries "traits" again).
local session = { worked = false, blocked = false, traitsWorked = false, traitsBlocked = false }
local message        -- { text =, kind = "stop" | "done" | "info" } for the tab

local function say(text, kind)
  message = { text = text, kind = kind }
  R2F.Print(text)
end

-- Redraw the Talents tab (label "Learning X / N", locks, trees). It's a
-- no-op while the tab isn't showing; the run itself never depends on the UI.
local function notify()
  if R2F.TalentPanel then R2F.TalentPanel.Refresh() end
end

-- The points the confirm popup promises, one entry per point, in learning
-- order: Talents.LearnList, the very list the preview hands its "now" points
-- out from, so the run learns exactly the gold +N cells, in that order.
-- target = the talent's rank once this point has landed. nodeID = its trait
-- node, the "traits" mode's address; the order is untouched.
function Talents.LearnPoints(plan)
  local out, taken = {}, {}
  for i, e in ipairs(Talents.LearnList(plan)) do
    if i > plan.learnNow then break end
    taken[e] = (taken[e] or 0) + 1
    out[#out + 1] = { tab = e.tab, index = e.index, name = e.name, tier = e.tier,
                      column = e.column, target = e.rank + taken[e], nodeID = e.nodeID }
  end
  return out
end

-- Which way talents get learned on this client:
--   "preview"  Blizzard's own preview/commit API exists AND is switched on
--              (Wrath-style; the previewTalents CVar). Preferred when there:
--              we only fill Blizzard's preview; its own Learn button commits.
--   "direct"   LearnTalent(tab, index), one point at a time (Classic).
--   "none"     no write API at all, or this session saw it refused with no
--              other explanation before it ever worked: addon learning is
--              off (the player spends the points in Blizzard's window).
-- The CVar test matters: a client can carry the preview functions without
-- the feature being on (shared code), and filling a preview nobody sees
-- would learn nothing.
-- The trees are read through C_Traits, so a talent's (tab, index)
-- is OUR address (pane, position in GetTreeNodes order), not Classic's
-- talent-table index. LearnTalent and AddPreviewTalentPoints take Classic's
-- (tab, index). Both are irreversible-ish writes, so they are only used on a
-- client that also has Classic's GetTalentInfo (the "preview" and "direct"
-- modes require it) and, per point, only when GetTalentInfo names exactly this
-- talent at exactly this address. WoW Forever has no GetTalentInfo,
-- so there neither of those modes applies.
--   "traits" C_Traits.PurchaseRank(configID, nodeID), one point at a
--              time, committed and verified per point. The address is the
--              trait node itself (no Classic index to translate), checked
--              against the live config right before each write. Only when the
--              Classic modes don't apply, and never again this session once
--              anything in it looked wrong (session.traitsBlocked).
local function legacyMatches(tab, index, name)
  if type(GetTalentInfo) ~= "function" then return false end
  local ok, n = pcall(GetTalentInfo, tab, index)
  return ok and n == name
end

-- Everything the "traits" mode calls, present as functions. CommitConfig is
-- deliberately NOT required: whether a purchase needs it can only be seen at
-- run time (purchasePoint), and without it a staged point is handed to the
-- player's own Apply Changes button instead.
local function traitsWritable()
  return type(C_Traits) == "table" and type(C_SpecializationInfo) == "table"
    and type(C_Traits.PurchaseRank) == "function" and type(C_Traits.GetNodeInfo) == "function"
    and type(C_Traits.GetConfigInfo) == "function" and type(C_Traits.GetTreeNodes) == "function"
end

function Talents.LearnMode()
  local legacy = type(GetTalentInfo) == "function"
  if legacy and type(AddPreviewTalentPoints) == "function" and type(LearnPreviewTalents) == "function"
     and GetCVarBool then
    local ok, on = pcall(GetCVarBool, "previewTalents")
    if ok and on then return "preview" end
  end
  if legacy and type(LearnTalent) == "function" and not session.blocked then return "direct" end
  if traitsWritable() and not session.traitsBlocked then return "traits" end
  return "none"
end

local function packed(...) return { n = select("#", ...), ... } end

-- Prerequisites (GetTalentPrereqs). Classic returns
-- tier, column, isLearnable per prerequisite. We look the prerequisite up in
-- the live tree and require it maxed (the Classic rule) rather than trust
-- isLearnable, whose exact meaning can't be confirmed outside the game.
-- No API or an error: no extra check here; the server still refuses an
-- illegal point and the rank re-read after LearnTalent stops the run then.
-- Only at an address Classic's API confirms (legacyMatches). Without
-- it (WoW Forever) (tab, index) is our C_Traits address and GetTalentPrereqs,
-- if a client had it, would describe some other talent; the "traits" mode
-- asks the trait node itself instead (purchasePoint's canPurchaseRank).
local function prereqsMet(p, tree)
  if not GetTalentPrereqs or not legacyMatches(p.tab, p.index, p.name) then return true end
  local got = packed(pcall(GetTalentPrereqs, p.tab, p.index))
  if not got[1] then return true end
  for i = 2, got.n, 3 do
    local tier, column = got[i], got[i + 1]
    if type(tier) == "number" and type(column) == "number" then
      for _, x in ipairs(tree.talents) do
        if x.tier == tier and x.column == column and x.rank < x.maxRank then return false end
      end
    end
  end
  return true
end

-- Re-check ONE point against the live game right before it's spent. The
-- point list was made when the popup opened; since then the player may have
-- spent points in Blizzard's window, levelled, entered combat and left it, or
-- the server refused something. So nothing precomputed is trusted for the
-- write itself: the whole preview is re-run (hash, sanity checks, conflicts)
-- and the tier rule and prerequisites are checked on live ranks.
-- Returns "ok" | "have" (the game already has this rank) | "nopoints" |
-- "locked" (tier / prerequisite not met) | "changed" (trees or build moved).
local function verify(r, p)
  local plan = Talents.Preview(r.text).plan
  if not plan or #plan.conflicts > 0 then return "changed" end
  local tree = plan.trees[p.tab]
  local e
  for _, x in ipairs(tree and tree.talents or {}) do
    if x.index == p.index then e = x; break end
  end
  if not e or e.name ~= p.name then return "changed" end
  if e.rank >= p.target then return "have" end
  -- Points go one at a time and in order, so this talent is exactly one short.
  if e.rank ~= p.target - 1 then return "changed" end
  if Talents.FreePoints() <= 0 then return "nopoints" end
  -- Classic tier rule: 5 points in this tree per tier above the first.
  if tree.current < (e.tier - 1) * 5 then return "locked" end
  if not prereqsMet(p, tree) then return "locked" end
  return "ok"
end

-- ---------------------------------------------------------------------------
-- C_Traits helpers for the "traits" mode
-- ---------------------------------------------------------------------------
-- Node fields, retail meaning (the API family Forever's client carries; not
-- every field is confirmed on Forever, so each one is optional here):
--   activeRank    the APPLIED rank (what the reader shows)
--   currentRank   the rank INCLUDING changes staged in the client but not yet
--                 applied (Blizzard's window shows those as pending)
--   ranksPurchased  purchased ranks (staged included); older/other name
local function traitNode(configID, nodeID)
  local node = call(C_Traits.GetNodeInfo, configID, nodeID)
  if type(node) ~= "table" or not node.ID or node.ID == 0 then return nil end
  return node
end

-- Same fallback as readNode's rank, so "applied" means one thing everywhere.
local function appliedOf(node) return node.activeRank or node.ranksPurchased or 0 end

local function stagedOf(node)
  if type(node.currentRank) == "number" then return node.currentRank end
  if type(node.ranksPurchased) == "number" then return node.ranksPurchased end
  return nil
end

-- Un-applied (staged) changes anywhere in the config, other than on node
-- `skip`. Why it matters: a commit applies EVERYTHING staged, so committing
-- while the player has half-made changes in Blizzard's window would apply
-- talents they never confirmed in our popup. An unreadable config counts as
-- "yes" (stop): never commit blind.
-- Points staged in the config according to its currency (applied free
-- points minus free points with staged changes), or nil if unreadable.
local function stagedPoints(configID)
  local applied, withStaged = traitFreePoints(configID, true), traitFreePoints(configID, false)
  if not (applied and withStaged) then return nil end
  return applied - withStaged
end

local function pendingElsewhere(configID, skip)
  -- The currency's view too, so staging is seen even on a client whose node
  -- fields don't show it. One staged point is expected right after our own
  -- purchase (skip given), none before it.
  local d = stagedPoints(configID)
  if d and d > (skip and 1 or 0) then return true end
  local config = call(C_Traits.GetConfigInfo, configID)
  if type(config) ~= "table" or type(config.treeIDs) ~= "table" then return true end
  for _, treeID in ipairs(config.treeIDs) do
    for _, nodeID in ipairs(call(C_Traits.GetTreeNodes, treeID) or {}) do
      if nodeID ~= skip then
        local node = traitNode(configID, nodeID)
        local s = node and stagedOf(node)
        if s and s ~= appliedOf(node) then return true end
      end
    end
  end
  return false
end

-- Point p is sitting in the run's config bought but not applied (its node
-- says so, or the currency shows staged points: see pendingElsewhere).
local function stagedPending(r, p)
  if not (C_Traits and r.configID and p.nodeID) then return false end
  local node = traitNode(r.configID, p.nodeID)
  local s = node and stagedOf(node)
  if s ~= nil and s > appliedOf(node) then return true end
  local d = stagedPoints(r.configID)
  return d ~= nil and d > 0
end

-- The talent's APPLIED rank in the live game, or nil when it can't be
-- confirmed to be this very talent. Classic: GetTalentInfo at the Classic
-- address. "traits": the trait node in the run's
-- config, through the reader's own readNode (activeRank + the name check).
local function liveRank(r, p)
  if r.mode == "traits" then
    local configID = liveConfigID()
    if not configID or configID ~= r.configID or not p.nodeID then return nil end
    local x = readNode(configID, p.nodeID, 0)
    if not x or x.name ~= p.name then return nil end
    return x.rank
  end
  if not GetTalentInfo then return nil end
  local name, _, _, _, rank = GetTalentInfo(p.tab, p.index)
  if name ~= p.name then return nil end
  return rank or 0
end

-- Did point p land? Classic: the rank re-read. "traits": the applied rank
-- AND, independently, the free points (read with staged changes excluded)
-- having gone down since the send. Two
-- different API answers must agree, because the one thing this mode must
-- never do is call a point learned when it isn't. If activeRank turned out to
-- count staged ranks on this client, the rank alone would say "yes" right
-- after a purchase that was never applied; the free points would still say
-- "no". Cost: a level-up landing in the same moment (+1 free) makes a real
-- point look unconfirmed -> a stop and learning off, the safe direction.
local function landed(r, p)
  local rank = liveRank(r, p)
  if not (rank and rank >= p.target) then return false end
  if r.mode ~= "traits" then return true end
  local free = Talents.FreePointsInfo()
  return free ~= nil and r.freeBefore ~= nil and free < r.freeBefore
end

-- Stops that "Learn talents" can pick up again from the same point. The
-- others (no points, tier/prerequisite, trees changed) need a fresh preview,
-- so the next click starts over with a new popup. "pending" resumes once
-- Blizzard's window is applied or undone.
local RESUMABLE = { combat = true, user = true, rejected = true, pending = true }

-- The "blocked" hint goes on a refusal when the mode that refused is now
-- switched off for this session.
local function blockedNow(r)
  if r.mode == "traits" then return session.traitsBlocked end
  return session.blocked
end

local function stopText(r, why, name)
  if why == "combat" then return L.TALENT_STOP_COMBAT:format(r.done, r.total) end
  if why == "user" then return L.TALENT_STOP_USER:format(r.done, r.total) end
  if why == "rejected" then
    local text = L.TALENT_STOP_REJECTED:format(name, r.done, r.total)
    if blockedNow(r) then text = text .. " " .. L.TALENT_BLOCKED_HINT end
    return text
  end
  if why == "staged" then
    return L.TALENT_STOP_STAGED:format(name, r.done, r.total) .. " " .. L.TALENT_BLOCKED_HINT
  end
  if why == "unavailable" then return L.TALENT_UNAVAILABLE end
  if why == "pending" then return L.TALENT_STOP_PENDING:format(r.done, r.total) end
  if why == "locked" then return L.TALENT_STOP_LOCKED:format(name, r.done, r.total) end
  if why == "nopoints" then return L.TALENT_STOP_NOPOINTS:format(r.done, r.total) end
  return L.TALENT_STOP_CHANGED:format(r.done, r.total)
end

local function stop(r, why, p)
  r.phase, r.why = "stopped", why
  -- New token: a timeout or event still on its way for the old point is
  -- ignored (the point may still land; lateCheck counts it then).
  r.token = r.token + 1
  r.resumable = RESUMABLE[why] or false
  say(stopText(r, why, p and p.name or ""), "stop")
  notify()
end

local function finish(r)
  r.phase = "done"
  r.token = r.token + 1
  say(r.done == 1 and L.TALENT_LEARNED_ONE or L.TALENT_LEARNED:format(r.done), "done")
  notify()
end

-- The next point to spend, skipping points the game already has (spent by the
-- player in Blizzard's window, or an answer that arrived after a stop).
-- Returns the point, or nil after stopping or finishing the run.
local function nextPoint(r)
  while true do
    local p = r.points[r.pos]
    if not p then finish(r); return nil end
    local check = verify(r, p)
    if check == "have" then
      r.done, r.pos = r.done + 1, r.pos + 1
    elseif check == "ok" then
      return p
    else
      stop(r, check, p)
      return nil
    end
  end
end

-- The ONLY LearnTalent call in the addon.
-- Combat is checked here, at the write, not just when the button was clicked:
-- a run spans many server round trips and combat can start between any two.
-- R2F.InCombat() also covers the moment PLAYER_REGEN_DISABLED is handled,
-- when InCombatLockdown() is still false.
local function learnPoint(p)
  if R2F.InCombat() then return false, "combat" end
  -- Never send a point to an address Classic's API doesn't confirm is
  -- this very talent (see legacyMatches).
  if not legacyMatches(p.tab, p.index, p.name) then return false, "mismatch" end
  if not pcall(LearnTalent, p.tab, p.index) then return false, "rejected" end
  return true
end

-- The ONLY C_Traits writes in the addon: PurchaseRank, and CommitConfig when
-- the purchase turned out to be
-- staged. Same order as learnPoint: combat first, then the address, then the
-- write; nothing is sent unless every check passes.
--
-- Signature: retail's C_Traits.PurchaseRank(configID, nodeID) -> success
-- (boolean), on the same (configID, nodeID) pair every C_Traits reader here
-- already uses. Only `false` or an error count as "refused" at once;
-- `true` or nothing proves nothing: the read-back (landed) decides.
--
-- Staged or applied at once? In retail, PurchaseRank only STAGES the change
-- in the client's copy of the config (Blizzard's window shows it pending and
-- lights "Apply Changes"); C_Traits.CommitConfig(configID) sends what's
-- staged to the server, which answers with TRAIT_CONFIG_UPDATED (or
-- CONFIG_COMMIT_FAILED). Forever's window has the same "Apply Changes"
-- button, but rather than assume, it is read off the node right after the
-- call. A server can't
-- answer inside the call, so ANY rank change visible right after it is the
-- client's local (staged) copy:
--   a rank moved      -> staged: commit exactly this one point, and only when
--                        nothing else is staged. Without CommitConfig, wait:
--                        landed() never counts a merely staged point, so it
--                        ends as a "waiting in Blizzard's window" stop.
--   nothing moved     -> the server may apply it later; wait, landed() decides
--                        (this also catches a "true" that changed nothing).
-- One commit per point, not one at the end: each point is then one server
-- round trip, exactly like Classic's LearnTalent, so every guard (verify
-- before each point, per-point combat check, read-back, timeout, resume, no
-- double send) applies unchanged, and at most one point is ever un-applied.
-- The read-back is what makes either answer (staged or immediate) safe.
-- Returns true (sent; wait for the answer) or false, why: "combat" |
-- "mismatch" | "pending" | "locked" | "rejected" | "staged" | "stopped" (the
-- run was already stopped inside the call, e.g. ADDON_ACTION_FORBIDDEN).
-- What the last "traits" points did, for /r2f debug traits (kept for the session only).
local traitLines = {}
local function traitLog(line)
  traitLines[#traitLines + 1] = line
  if #traitLines > 12 then table.remove(traitLines, 1) end
end

-- /r2f debug traits: what the last "traits" points saw, plus the current point's node and the
-- free points right now (run it right after a stop).
function Talents.DebugTraits()
  R2F.Print("traits: mode " .. tostring(Talents.LearnMode()) .. ", blocked " .. tostring(session.traitsBlocked)
    .. ", worked " .. tostring(session.traitsWorked))
  for _, line in ipairs(traitLines) do R2F.Print("  " .. line) end
  local configID = liveConfigID()
  local r = run
  local p = r and r.points[r.pos]
  if configID and p and p.nodeID then
    local node = traitNode(configID, p.nodeID)
    if node then
      R2F.Print(("  now %s: active=%s current=%s purchased=%s canPurchase=%s free(applied)=%s free(staged)=%s"):format(
        p.name, tostring(node.activeRank), tostring(node.currentRank), tostring(node.ranksPurchased),
        tostring(node.canPurchaseRank), tostring(traitFreePoints(configID, true)), tostring(traitFreePoints(configID, false))))
    end
  end
end

Talents.COMMIT_RETRY = 0.3
Talents.COMMIT_TRIES = 6

local function purchasePoint(r, p)
  r.freeBefore = nil
  if R2F.InCombat() then return false, "combat" end
  -- The config the run started on (a spec switch changes it), and the node
  -- there is still this very talent, exactly one applied rank short.
  local configID = liveConfigID()
  if not configID or configID ~= r.configID or not p.nodeID then return false, "mismatch" end
  local x = readNode(configID, p.nodeID, 0)
  if not x or x.name ~= p.name or x.rank ~= p.target - 1 then return false, "mismatch" end
  local node = traitNode(configID, p.nodeID)
  if not node then return false, "mismatch" end
  -- Nothing staged anywhere, this node included: a commit must only ever
  -- apply the one point the player confirmed, and a point already staged
  -- here must not get a second rank stacked on it (no double send).
  if pendingElsewhere(configID, nil) then return false, "pending" end
  -- The node's / config's own word, when the client gives it (retail
  -- fields). Absent = no extra check; the server still refuses and the
  -- read-back stops the run then.
  if node.canPurchaseRank == false then return false, "locked" end
  if type(C_Traits.CanEditConfig) == "function" then
    local ok, can = pcall(C_Traits.CanEditConfig, configID)
    if ok and can == false then return false, "rejected" end
  end
  -- The second, independent confirmation landed() needs. verify() has just
  -- checked there is at least one free point, so this is a real number.
  r.freeBefore = Talents.FreePointsInfo()
  if not r.freeBefore then return false, "mismatch" end
  local ok, res = pcall(C_Traits.PurchaseRank, configID, p.nodeID)
  if run ~= r or r.phase ~= "learning" then return false, "stopped" end
  if not ok or res == false then return false, "rejected" end
  node = traitNode(configID, p.nodeID)
  if not node then return false, "rejected" end
  local moved = math.max(appliedOf(node), stagedOf(node) or 0)
  traitLog(("%s: purchase=%s active=%s current=%s purchased=%s free(applied)=%s free(staged)=%s CommitConfig=%s"):format(
    p.name, tostring(res), tostring(node.activeRank), tostring(node.currentRank), tostring(node.ranksPurchased),
    tostring(traitFreePoints(configID, true)), tostring(traitFreePoints(configID, false)), type(C_Traits.CommitConfig)))
  if moved < p.target then return true end
  if type(C_Traits.CommitConfig) ~= "function" then return true end
  -- More than this one rank moved, or something else got staged meanwhile:
  -- don't commit what nobody confirmed.
  if moved > p.target or pendingElsewhere(configID, p.nodeID) then return false, "staged" end
  local cok, cres = pcall(C_Traits.CommitConfig, configID)
  traitLog(("%s: CommitConfig ok=%s result=%s"):format(p.name, tostring(cok), tostring(cres)))
  if run ~= r or r.phase ~= "learning" then return false, "stopped" end
  if cok and cres == false and C_Timer and C_Timer.After then
    -- Seen in game (2026-10-16): the commit right after the previous point's commit answers false
    -- (the game is still busy applying it). The point is staged and nothing else is, so ask again a
    -- few times; if it never takes, the point's timeout ends the run as "waiting in Blizzard's window".
    local function again(n)
      C_Timer.After(Talents.COMMIT_RETRY, function()
        if run ~= r or r.phase ~= "learning" or r.waiting ~= p then return end
        if pendingElsewhere(configID, p.nodeID) then return end      -- someone else staged something: never commit it
        local again_ok, again_res = pcall(C_Traits.CommitConfig, configID)
        traitLog(("%s: CommitConfig again (%d) ok=%s result=%s"):format(p.name, n, tostring(again_ok), tostring(again_res)))
        if again_ok and again_res ~= false then return end
        if n < Talents.COMMIT_TRIES then again(n + 1) end
      end)
    end
    again(1)
    return true
  end
  if not cok or cres == false then return false, "staged" end
  return true
end

local stepSend, settle

-- A point that didn't land. Classic: a block is only suspected when
-- LearnTalent never worked this session. "traits": ANY refusal,
-- error, failed commit or unconfirmed point switches addon learning off
-- for the session at once; nothing more is fired at C_Traits until a /reload. If the
-- point is sitting staged in Blizzard's window, the message says so: the
-- player's Apply Changes keeps it (lateCheck counts it), undo drops it.
local function reject(r, p, why)
  r.waiting = nil
  r.late = p          -- if the answer was only slow, lateCheck still counts it
  if r.mode == "traits" then
    session.traitsBlocked = true
    if why == "staged" or stagedPending(r, p) then return stop(r, "staged", p) end
    return stop(r, "rejected", p)
  end
  if not session.worked then session.blocked = true end
  stop(r, "rejected", p)
end

-- One point, then wait: CHARACTER_POINTS_CHANGED / TRAIT_CONFIG_UPDATED
-- (OnPointsChanged), CONFIG_COMMIT_FAILED (OnCommitFailed) or the timeout,
-- whichever comes first, decides via settle(). The same for both write
-- modes; only the "spend this one point" call differs (r.mode).
stepSend = function(r)
  if run ~= r or r.phase ~= "learning" then return end
  if R2F.InCombat() then return stop(r, "combat", r.points[r.pos]) end
  local p = nextPoint(r)
  if not p then return end
  r.waiting = p
  r.token = r.token + 1
  local tok = r.token
  notify()
  local ok, why
  if r.mode == "traits" then
    ok, why = purchasePoint(r, p)
  else
    ok, why = learnPoint(p)
  end
  if not ok then
    if why == "stopped" then return end
    r.waiting = nil
    if why == "combat" then return stop(r, "combat", p) end
    -- Nothing was sent, so it's no sign the write is blocked: a plain
    -- "your talents changed" stop, not a refusal.
    if why == "mismatch" then return stop(r, "changed", p) end
    if why == "pending" or why == "locked" then return stop(r, why, p) end
    return reject(r, p, why)
  end
  -- ADDON_ACTION_FORBIDDEN can fire inside the write itself and has already
  -- stopped the run (Talents.OnActionBlocked).
  if r.phase ~= "learning" then return end
  if C_Timer and C_Timer.After then
    local wait = r.mode == "traits" and Talents.TRAITS_TIMEOUT or Talents.LEARN_TIMEOUT
    C_Timer.After(wait, function() settle(r, tok, true) end)
    -- Also look every POLL seconds, not only on the game's events and the timeout: when the game
    -- sends no event for an applied point, each point would cost the whole timeout (2 s in "traits"
    -- mode). A look that finds the point continues at once; one that doesn't changes nothing
    -- (settle without `final` never stops).
    local function poll()
      C_Timer.After(Talents.POLL, function()
        if run ~= r or r.token ~= tok or r.phase ~= "learning" or not r.waiting then return end
        settle(r, tok, false)
        if run == r and r.token == tok and r.waiting then poll() end
      end)
    end
    poll()
  end
end

-- Did the point land? (landed: the rank re-read; "traits" also the free
-- points.) Not yet on an event: keep waiting (the event also
-- fires for other reasons, e.g. a level-up). Not yet when it's final (the
-- timeout): stop, never continue past it.
-- resend = this was a point from before a stop that we only waited for (see
-- begin): not there after the wait = it never got through, so send it now.
-- Classic only: in "traits" a purchase whose commit is still on its way may
-- be invisible locally, and a second purchase could then land BOTH, so a
-- traits point is never sent twice; not there after the wait = a refusal.
settle = function(r, tok, final, resend)
  if run ~= r or r.token ~= tok or r.phase ~= "learning" or not r.waiting then return end
  local p = r.waiting
  if landed(r, p) then
    r.waiting = nil
    r.done, r.pos = r.done + 1, r.pos + 1
    if r.mode == "traits" then
      session.traitsWorked = true
    else
      session.worked, session.blocked = true, false
    end
    stepSend(r)
  elseif final and resend and r.mode ~= "traits" then
    r.waiting = nil
    stepSend(r)
  elseif final then
    reject(r, p)
  end
end

-- After a stop, the point that was on its way may still land (a slow
-- server, combat started right after it was sent, or the player clicked
-- Apply Changes on a staged point). Count it. Classic: if it was a "refused"
-- stop, LearnTalent does work after all, so it stays on. "traits" stays
-- off for the session (see session).
local function lateCheck(r)
  local p = r.late
  if not p then return end
  if not landed(r, p) then return end
  r.late = nil
  if r.mode == "traits" then
    session.traitsWorked = true
  else
    session.worked, session.blocked = true, false
  end
  if r.points[r.pos] == p then r.done, r.pos = r.done + 1, r.pos + 1 end
  if r.pos > r.total then return finish(r) end
  if r.why == "rejected" or r.why == "staged" then
    say(L.TALENT_LATE:format(p.name, r.done, r.total), "stop")
  else
    say(stopText(r, r.why, p.name), "stop")
  end
  notify()
end

local function begin(r)
  if run ~= r then return end       -- cancelled while it waited for combat to end
  local pending = r.late
  r.waiting, r.late = nil, nil
  message = nil
  local mode = Talents.LearnMode()
  if mode == "none" then
    r.mode = "none"
    return stop(r, "unavailable", r.points[r.pos])
  end
  r.mode, r.phase = mode == "traits" and "traits" or "direct", "learning"
  -- The config this (part of the) run writes to; every point checks the
  -- live one still matches.
  if r.mode == "traits" then r.configID = liveConfigID() end
  if pending and C_Timer and C_Timer.After then
    -- A point sent before the stop may still be on its way (Stop, then Learn
    -- talents clicked right away). Sending it again now could land BOTH: one
    -- rank more than the build wants, in a talent that may be at its planned
    -- maximum, which only a trainer reset undoes. So wait for it first,
    -- exactly like for a point just sent; only if it's still not there after
    -- the timeout is it sent again (settle's resend; never in "traits").
    -- Without C_Timer there's no way to wait; it is sent again at once (every
    -- Classic Era client has C_Timer).
    r.waiting = pending
    r.token = r.token + 1
    local tok = r.token
    notify()
    local wait = r.mode == "traits" and Talents.TRAITS_TIMEOUT or Talents.LEARN_TIMEOUT
    C_Timer.After(wait, function() settle(r, tok, true, true) end)
    return
  end
  stepSend(r)
end

-- After the confirm popup's Learn (TalentPanel). `list` = LearnPoints(plan)
-- as counted in the popup: a run never learns more than the player agreed to,
-- even if a level-up adds points meanwhile. Accepted in combat (popup opened
-- before combat): the start waits for PLAYER_REGEN_ENABLED in
-- Macros.RunOrQueue, the queue every confirmed write in the addon uses,
-- and begin() re-checks everything when it runs. Returns the run.
function Talents.StartLearn(text, list)
  local r = { text = text, points = list, total = #list, done = 0, pos = 1,
              phase = "queued", token = 0, resumable = false }
  run = r
  message = nil
  notify()
  R2F.Macros.RunOrQueue(function() begin(r) end, L.TALENT_LEARN_QUEUED)
  return r
end

-- A stopped run for this exact link that Learn talents can continue; no
-- second popup, same X of Y.
function Talents.CanResume(text)
  local r = run
  return r ~= nil and r.phase == "stopped" and r.resumable and r.text == text and r.pos <= r.total
end

function Talents.ResumeLearn()
  local r = run
  if not (r and r.phase == "stopped" and r.resumable) then return false end
  begin(r)
  return true
end

-- The tab's Stop button. A point already sent may still land (lateCheck).
function Talents.StopLearn()
  local r = run
  if not r then return end
  if r.phase == "queued" then
    run, message = nil, nil        -- the queued start finds run ~= r and does nothing
    notify()
  elseif r.phase == "learning" then
    if r.waiting then r.late, r.waiting = r.waiting, nil end
    stop(r, "user", r.points[r.pos])
  end
end

function Talents.LearnBusy()
  local r = run
  return r ~= nil and (r.phase == "queued" or r.phase == "learning")
end

-- New link previewed or Cancel: forget a stopped / finished run and its
-- message. Refused while a run is active (the tab is locked then anyway).
function Talents.ResetLearn()
  if Talents.LearnBusy() then return false end
  run, message = nil, nil
  return true
end

-- { phase = "idle" | "queued" | "learning" | "stopped" | "done",
--   mode ("direct" | "traits" | "none"), done, total, current (the point
--   being learned, 1-based), text, resumable, point }
function Talents.LearnStatus()
  local r = run
  if not r then return { phase = "idle" } end
  return { phase = r.phase, mode = r.mode, done = r.done, total = r.total,
           current = math.min(r.done + 1, r.total), text = r.text, resumable = r.resumable,
           point = r.points[r.pos] }
end

function Talents.LearnMessage() return message end

-- CHARACTER_POINTS_CHANGED, TRAIT_CONFIG_UPDATED and
-- TRAIT_TREE_CURRENCY_INFO_UPDATED (Core.lua, before the tab's refresh).
-- Clients differ in which of them fire for an applied point, so none is
-- trusted on its own: each one only makes settle() re-read
-- the game (landed), and the timeout is the final word.
function Talents.OnPointsChanged()
  local r = run
  if not r then return end
  if r.phase == "learning" and r.waiting then
    -- Without C_Timer there is no timeout, so this event is the final word.
    settle(r, r.token, not (C_Timer and C_Timer.After))
  elseif r.phase == "stopped" then
    lateCheck(r)
  end
end

-- CONFIG_COMMIT_FAILED (Core.lua; retail's "the server refused the commit",
-- args: configID). The server's explicit no for the point in flight: settle
-- it as final now (landed() still gets the last word, so a point that did
-- land is counted) instead of waiting for the timeout.
function Talents.OnCommitFailed(configID)
  local r = run
  if not (r and r.mode == "traits" and r.phase == "learning" and r.waiting) then return end
  if configID ~= nil and configID ~= r.configID then return end
  settle(r, r.token, true)
end

-- PLAYER_REGEN_DISABLED (Core.lua): stop AT ONCE, mid-run, not only
-- refuse to start. The point already sent can't be called back; it is
-- counted if it lands (lateCheck). No new write goes out after this:
-- learnPoint and purchasePoint check R2F.InCombat(), which is true from this
-- event on.
function Talents.OnCombat()
  local r = run
  if r and r.phase == "learning" then
    if r.waiting then r.late, r.waiting = r.waiting, nil end
    stop(r, "combat", r.points[r.pos])
  end
end

-- ADDON_ACTION_FORBIDDEN / ADDON_ACTION_BLOCKED (Core.lua, our addon only):
-- the game's own word that it refused a call. For LearnTalent that is the
-- clearest "blocked for addons" signal there is, so it switches addon
-- learning off for this session at once, even if a point worked before, and the point in
-- flight is settled as refused now. The same for the C_Traits writes
-- (PurchaseRank / CommitConfig), on their own flag.
function Talents.OnActionBlocked(fn)
  if type(fn) ~= "string" then return end
  local r = run
  if fn:find("LearnTalent", 1, true) then
    session.blocked, session.worked = true, false
    if r and r.mode ~= "traits" and r.phase == "learning" and r.waiting then settle(r, r.token, true) end
  elseif fn:find("PurchaseRank", 1, true) or fn:find("CommitConfig", 1, true) then
    session.traitsBlocked = true
    if r and r.mode == "traits" and r.phase == "learning" and r.waiting then settle(r, r.token, true) end
  end
end

-- "preview" mode (the client has Blizzard's preview API, so Blizzard's own
-- Learn button confirms): put the points into Blizzard's
-- preview in the same order and open the talent window. Nothing is learned
-- until the player clicks Blizzard's button, so our popup isn't shown, and
-- LearnPreviewTalents (the commit) is never called by us. Returns the number
-- of points placed.
function Talents.FillPreview(plan)
  if R2F.InCombat() then return 0 end
  local n = 0
  local list = Talents.LearnList(plan)
  local i = 1
  while i <= plan.learnNow do
    local e, count = list[i], 1
    while i + count <= plan.learnNow and list[i + count] == e do count = count + 1 end   -- points in a row go in one call
    if not legacyMatches(e.tab, e.index, e.name) then break end
    if not pcall(AddPreviewTalentPoints, e.tab, e.index, count) then break end
    n, i = n + count, i + count
  end
  say(L.TALENT_PREVIEW_FILLED:format(n), "info")
  notify()
  return n
end

-- Test hook: forget what this session learned about LearnTalent.
function Talents.ResetSession()
  session.worked, session.blocked, session.traitsWorked, session.traitsBlocked = false, false, false, false
end
