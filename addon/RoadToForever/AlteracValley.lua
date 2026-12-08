-- AlteracValley.lua: per-character Alterac Valley counter (Tweaks > Alerts, off until ticked).
--
-- Counts wins and losses from the day it is ticked, measures the reputation each match really gave (the standing when you
-- walked in against the standing when you left, so the end-of-match reputation is included) and says about how many more
-- matches reach Exalted at your own average. Quest and Mark hand-ins outside the battleground are not part of the average.
--
-- Read-only: instance, battlefield and reputation getters. Saved in R2FCharDB.av:
--   wins, losses, winRep, lossRep, winRepN, lossRepN (matches whose reputation could be read),
--   log = { { when, won, rep, secs, kills, hks, deaths }, ... } newest first (the PvP tab, UI/PvP.lua),
--   current = { start, won, began, ended, kills, hks, deaths }.

local _, R2F = ...
local L = R2F.L

local AV = {}
R2F.AlteracValley = AV

local MAP_ID = 30                                    -- Alterac Valley
local FACTION = { Alliance = 730, Horde = 729 }      -- Stormpike Guard, Frostwolf Clan
local EXALTED = 42000                                -- reputation counted from 0 Neutral
AV.EXALTED = EXALTED
local KEEP = 50                                      -- matches kept in the list

local function db()
  return R2F.Library.cdb.av
end

local function inValley()
  if not GetInstanceInfo then return false end
  local ok, id = pcall(function() return (select(8, GetInstanceInfo())) end)
  return ok and id == MAP_ID
end

-- Reputation with your side's Alterac Valley faction, counted from 0 Neutral, or nil when the game gives no answer.
function AV.Reputation()
  local side = UnitFactionGroup and (UnitFactionGroup("player"))
  local id = FACTION[side or ""]
  if not id then return nil end
  local value
  if C_Reputation and C_Reputation.GetFactionDataByID then
    local ok, data = pcall(C_Reputation.GetFactionDataByID, id)
    if ok and type(data) == "table" then value = data.currentStanding end
  elseif GetFactionInfoByID then
    local ok, v = pcall(function() return (select(6, GetFactionInfoByID(id))) end)
    if ok then value = v end
  end
  if type(value) ~= "number" or R2F.Util.isSecret(value) then return nil end
  return value
end

-- 0 = Horde won, 1 = Alliance won, nil = still running.
local function winner()
  local value
  if C_PvP and C_PvP.GetActiveMatchWinner and C_PvP.IsMatchComplete then
    local ok, done = pcall(C_PvP.IsMatchComplete)
    if ok and done == true then
      local ok2, w = pcall(C_PvP.GetActiveMatchWinner)
      if ok2 then value = w end
    end
  end
  if value == nil and GetBattlefieldWinner then
    local ok, w = pcall(GetBattlefieldWinner)
    if ok then value = w end
  end
  if type(value) ~= "number" or R2F.Util.isSecret(value) then return nil end
  return value
end

local function average(sum, n)
  if n == 0 then return nil end
  return math.floor(sum / n + 0.5)
end

local function clock()
  return time and time() or 0
end

-- Your own row of the end-of-match scoreboard: killing blows, honorable kills, deaths. Left empty when the game
-- gives no scoreboard.
local function readScore(c)
  if not (GetNumBattlefieldScores and GetBattlefieldScore and UnitName) then return end
  local me = UnitName("player")
  local ok, n = pcall(GetNumBattlefieldScores)
  if not ok or type(n) ~= "number" or R2F.Util.isSecret(n) then return end
  for i = 1, n do
    local ok2, name, kills, hks, deaths = pcall(GetBattlefieldScore, i)
    if ok2 and type(name) == "string" and not R2F.Util.isSecret(name) and name == me then
      local function number(v)
        if type(v) == "number" and not R2F.Util.isSecret(v) then return v end
      end
      c.kills, c.hks, c.deaths = number(kills), number(hks), number(deaths)
      return
    end
  end
end

-- Everything the PvP tab shows. A value the counter cannot know yet is nil.
function AV.Stats()
  local d = db()
  local total = d.wins + d.losses
  local s = { wins = d.wins, losses = d.losses, total = total, log = d.log,
              winAvg = average(d.winRep, d.winRepN), lossAvg = average(d.lossRep, d.lossRepN),
              gained = d.winRep + d.lossRep, per = average(d.winRep + d.lossRep, d.winRepN + d.lossRepN),
              rate = total > 0 and math.floor(d.wins * 100 / total + 0.5) or nil, rep = AV.Reputation() }
  if s.rep then
    s.left = math.max(0, EXALTED - s.rep)
    if s.per and s.per > 0 then s.matchesLeft = math.ceil(s.left / s.per) end
  end
  return s
end

local function redraw()
  if R2F.PvPTab then R2F.PvPTab.Refresh() end
end

-- The lines /r2f av prints.
function AV.Lines()
  local d = db()
  local total = d.wins + d.losses
  local lines = { L.AV_TOTAL:format(d.wins, d.losses, total) }
  local win, loss = average(d.winRep, d.winRepN), average(d.lossRep, d.lossRepN)
  if win or loss then
    lines[#lines + 1] = L.AV_AVERAGE:format(win and tostring(win) or "-", loss and tostring(loss) or "-")
  end
  local rep = AV.Reputation()
  if rep then
    local left = EXALTED - rep
    local per = average(d.winRep + d.lossRep, d.winRepN + d.lossRepN)
    if left <= 0 then
      lines[#lines + 1] = L.AV_EXALTED
    elseif per and per > 0 then
      lines[#lines + 1] = L.AV_LEFT:format(left, math.ceil(left / per))
    else
      lines[#lines + 1] = L.AV_LEFT_UNKNOWN:format(left)
    end
  end
  return lines
end

function AV.Print()
  for _, line in ipairs(AV.Lines()) do R2F.Print(line) end
  if not R2F.Gameplay.IsOn("avcount") then R2F.Print(L.AV_OFF) end
end

function AV.Reset()
  local d = db()
  d.wins, d.losses, d.winRep, d.lossRep, d.winRepN, d.lossRepN, d.current = 0, 0, 0, 0, 0, 0, nil
  d.log = {}
  redraw()
  R2F.Print(L.AV_RESET)
end

-- The match is over and you have left: book it.
local function finish()
  local d = db()
  local c = d.current
  d.current = nil
  if not c or c.won == nil then return end       -- left before it ended: not counted
  local now = AV.Reputation()
  local gained = now and c.start and (now - c.start) or nil
  if c.won then d.wins = d.wins + 1 else d.losses = d.losses + 1 end
  if gained and gained >= 0 then
    if c.won then
      d.winRep, d.winRepN = d.winRep + gained, d.winRepN + 1
    else
      d.lossRep, d.lossRepN = d.lossRep + gained, d.lossRepN + 1
    end
  end
  table.insert(d.log, 1, {
    when = c.ended or clock(), won = c.won, rep = gained,
    secs = c.began and c.ended and (c.ended - c.began) or nil,
    kills = c.kills, hks = c.hks, deaths = c.deaths,
  })
  while #d.log > KEEP do table.remove(d.log) end
  redraw()
  R2F.Print((c.won and L.AV_WON or L.AV_LOST):format(gained or 0))
  AV.Print()
end

local function check()
  local d = db()
  if not inValley() then
    if d.current then finish() end
    return
  end
  if not d.current then d.current = { start = AV.Reputation(), began = clock() } end
  if d.current.won == nil then
    local w = winner()
    if w == 0 or w == 1 then
      local side = UnitFactionGroup and (UnitFactionGroup("player"))
      d.current.won = (w == 1) == (side == "Alliance")
      d.current.ended = clock()
    end
  end
  if d.current.won ~= nil then readScore(d.current) end
end
AV.Check = check

R2F.Gameplay.Register({
  key = "avcount", group = "auto", title = "AV_TITLE", tip = "AV_TIP",
  events = {
    PLAYER_ENTERING_WORLD = check,
    ZONE_CHANGED_NEW_AREA = check,
    UPDATE_BATTLEFIELD_STATUS = check,
    UPDATE_BATTLEFIELD_SCORE = check,
    PVP_MATCH_COMPLETE = check,
  },
  onToggle = function(on)
    if on then check() else db().current = nil end
  end,
})
