-- Honor.lua: per-character honor and rank-point tracker (Tweaks > Alerts, off until ticked). The PvP tab shows it.
--
-- What the game gives (verified with /r2f debug honorprobe, docs/plans/honor-tab-plan.md, ledger C30 to C34):
--   Honor        currency 1792, up to 25,000, no weekly limit. Each gain announces itself with CURRENCY_DISPLAY_UPDATE and a
--                cause: 6 = an honorable kill (about +1), 49 = an objective (a flag capture) or, after PVP_MATCH_COMPLETE,
--                the end-of-match bonus.
--   Rank points  not a currency: faction 2800 ("PvP Rank Points") read through C_MajorFactions. Total points = the table at your
--                rank + the points into it. They arrive in the burst at the end of a match or on a quest turn-in, never
--                during a match. The weekly cap is a RANK (currentWeekProgressiveMaxLevel), in points the same table at it.
--   Match end    PVP_MATCH_COMPLETE(winner, seconds): winner 0 = Horde, 1 = Alliance, seconds = the match length.
--
-- Read-only: currency, faction, instance and quest getters and events. Saved in R2FCharDB.honor (Library.lua sets the defaults):
--   earned, week = { id, honor, rp }, today = { day, honor, rp }, src = { matchHonor, worldHonor, questHonor, otherHonor,
--   matchRp, questRp, otherRp }, perBG = { [id] = { name, wins, losses, winHonor, lossHonor, winRp, lossRp, secs, hks } },
--   log = { { when, bg, name, won, honor, kill, obj, bonus, rp, hks, kb, deaths, secs }, ... } newest first,
--   changes = { { when, kind, amount, cause, extra }, ... } newest first ("Did it count?"; a match line has extra = { won, rp }),
--   last = { points }, current = the match.

local _, R2F = ...
local L = R2F.L
local isSecret = R2F.Util.isSecret

local H = {}
R2F.Honor = H

local HONOR_CURRENCY = 1792
local RANK_FACTION = 2800
local SRC_KILL, SRC_OBJECTIVE = 6, 49
local KEEP_LOG, KEEP_CHANGES = 100, 50
local MERGE_WITHIN = 60            -- seconds: gains of one kind and cause within this are one line in the changes list
local TURN_IN_WINDOW = 5           -- seconds after a quest turn-in in which a gain is credited to the quest
H.MAX_RANK = 14
H.HONOR_CAP = 25000
-- Points from nothing to each rank (the game's own table is read first; this is for when it cannot be).
H.TOTALS = { 750, 1650, 2700, 3900, 5250, 6750, 8400, 10200, 12150, 14250, 16600, 19100, 21750, 24750 }
H.MIN_MATCHES = 3                  -- matches in one battleground before its averages are shown

local function num(v)
  if type(v) == "number" and v == v and not isSecret(v) then return v end
end

local function clock()
  return time and time() or 0
end

local function db()
  return R2F.Library.cdb.honor
end

-- ---------------------------------------------------------------------------
-- Readers: nil when the game gives no answer
-- ---------------------------------------------------------------------------

-- Honor now and its cap.
function H.Honor()
  local C = _G.C_CurrencyInfo
  if not (C and C.GetCurrencyInfo) then return nil end
  local ok, info = pcall(C.GetCurrencyInfo, HONOR_CURRENCY)
  if not ok or type(info) ~= "table" then return nil end
  local have, max = num(info.quantity), num(info.maxQuantity)
  if not have then return nil end
  return have, (max and max > 0) and max or H.HONOR_CAP
end

-- { rank, earned, need, max, cap, prevCap, week }: rank and points into it, the cost of the next rank, this week's cap rank.
function H.RankInfo()
  local CM = _G.C_MajorFactions
  if type(CM) ~= "table" then return nil end
  for _, fn in ipairs({ "GetMajorFactionProgressionInfo", "GetMajorFactionData" }) do
    if type(CM[fn]) == "function" then
      local ok, v = pcall(CM[fn], RANK_FACTION)
      if ok and type(v) == "table" and num(v.renownLevel) then
        return { rank = num(v.renownLevel), earned = num(v.renownReputationEarned) or 0, need = num(v.renownLevelThreshold),
                 max = num(v.maxLevel) or H.MAX_RANK, cap = num(v.currentWeekProgressiveMaxLevel),
                 prevCap = num(v.previousWeekProgressiveMaxLevel), week = num(v.weekNumber) }
      end
    end
  end
end

-- Rank points from nothing to a rank.
local thresholds = {}
function H.Threshold(rank)
  rank = math.min(math.floor(rank or 0), H.MAX_RANK)
  if rank <= 0 then return 0 end
  if thresholds[rank] then return thresholds[rank] end
  local CM = _G.C_MajorFactions
  local value
  if type(CM) == "table" and type(CM.GetTotalReputationForRenownLevel) == "function" then
    local ok, n = pcall(CM.GetTotalReputationForRenownLevel, RANK_FACTION, rank)
    n = ok and num(n) or nil
    if n and n > 0 then value = n end
  end
  value = value or H.TOTALS[rank]
  thresholds[rank] = value
  return value
end

-- All rank points, and the rank info they came from.
function H.Points()
  local r = H.RankInfo()
  if not r then return nil end
  return H.Threshold(r.rank) + r.earned, r
end

-- Seconds until the weekly reset, or nil.
function H.ResetIn()
  local D = _G.C_DateAndTime
  if not (D and D.GetSecondsUntilWeeklyReset) then return nil end
  local ok, s = pcall(D.GetSecondsUntilWeeklyReset)
  return ok and num(s) or nil
end

-- The side's lifetime honorable kills.
function H.LifetimeKills()
  if type(_G.GetPVPLifetimeStats) ~= "function" then return nil end
  local ok, hk = pcall(_G.GetPVPLifetimeStats)
  return ok and num(hk) or nil
end

-- ---------------------------------------------------------------------------
-- Day and week buckets
-- ---------------------------------------------------------------------------

local function weekId()
  local secs = H.ResetIn()
  if secs then return math.floor((clock() + secs + 1800) / 3600) end   -- the reset moment, to the hour
end

local function dayId()
  return type(_G.date) == "function" and _G.date("%Y%m%d") or nil
end

local function roll(d)
  local w, t = weekId(), dayId()
  if w and d.week.id ~= w then d.week = { id = w, honor = 0, rp = 0 } end
  if t and d.today.day ~= t then d.today = { day = t, honor = 0, rp = 0 } end
end

-- ---------------------------------------------------------------------------
-- Changes ("Did it count?"): the newest on top, gains of one kind and cause close together are merged
-- ---------------------------------------------------------------------------

local function note(kind, amount, cause, extra)
  local d = db()
  local top = d.changes[1]
  if not extra and top and top.kind == kind and top.cause == cause and not top.extra and clock() - top.when <= MERGE_WITHIN then
    top.amount, top.when = top.amount + amount, clock()
    return
  end
  table.insert(d.changes, 1, { when = clock(), kind = kind, amount = amount, cause = cause, extra = extra })
  while #d.changes > KEEP_CHANGES do table.remove(d.changes) end
end

local lastTurnIn, lastTurnInAt              -- the quest turned in last, and when

local function questCause()
  if lastTurnIn and lastTurnInAt and clock() - lastTurnInAt <= TURN_IN_WINDOW then return lastTurnIn end
end

local function redraw()
  if R2F.PvPTab then R2F.PvPTab.Refresh() end
end

-- ---------------------------------------------------------------------------
-- Gains
-- ---------------------------------------------------------------------------

local function addHonor(amount, source)
  local d = db()
  roll(d)
  d.earned = d.earned + amount
  d.week.honor, d.today.honor = d.week.honor + amount, d.today.honor + amount
  local c = d.current
  local quest = questCause()
  if quest and source == SRC_KILL then quest = nil end   -- a kill is a kill, even right after a turn-in
  if c and not quest then
    if source == SRC_KILL then
      c.killHonor, c.hkEvents = c.killHonor + amount, c.hkEvents + 1
    elseif source == SRC_OBJECTIVE then
      if c.complete then c.bonusHonor = c.bonusHonor + amount else c.objHonor = c.objHonor + amount end
    else
      c.otherHonor = c.otherHonor + amount
    end
    return
  end
  if quest then
    d.src.questHonor = d.src.questHonor + amount
    note("honor", amount, quest)
  elseif source == SRC_KILL then
    d.src.worldHonor = d.src.worldHonor + amount
    note("honor", amount, "kill")
  else
    d.src.otherHonor = d.src.otherHonor + amount
    note("honor", amount, "other")
  end
end

local function addRankPoints(amount)
  local d = db()
  roll(d)
  d.week.rp, d.today.rp = d.week.rp + amount, d.today.rp + amount
  local c = d.current
  local quest = questCause()
  if c and not quest then
    c.rp = c.rp + amount
    return
  end
  if quest then
    d.src.questRp = d.src.questRp + amount
    note("rp", amount, quest)
  else
    d.src.otherRp = d.src.otherRp + amount
    note("rp", amount, "other")
  end
end

-- Rank points: look at the total when the game says a faction moved. The first look only sets the baseline.
function H.CheckRank()
  local d = db()
  local points = H.Points()
  if not points then return end
  local last = d.last.points
  d.last.points = points
  if last and points > last then addRankPoints(points - last) end
end

-- ---------------------------------------------------------------------------
-- Matches
-- ---------------------------------------------------------------------------

-- Inside a battleground: true, its name and map id.
local function inBattleground()
  if not GetInstanceInfo then return false end
  local ok, name, kind, _, _, _, _, _, id = pcall(GetInstanceInfo)
  if not ok then return false end
  if kind ~= "pvp" then return false end
  return true, (type(name) == "string" and not isSecret(name)) and name or nil, num(id)
end

local function mySide()
  return UnitFactionGroup and (UnitFactionGroup("player"))
end

-- 0 = Horde won, 1 = Alliance won, nil = still running (the same readers as the Alterac Valley counter).
local function winnerNow()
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
  value = num(value)
  if value == 0 or value == 1 then return value end
end

local function setResult(c, winner)
  if winner ~= 0 and winner ~= 1 then return end
  c.won = (winner == 1) == (mySide() == "Alliance")
  c.ended = c.ended or clock()
end

-- Your own row of the end-of-match scoreboard: killing blows, honorable kills, deaths.
-- The scoreboard is asked for in three ways, newest first: the record by player GUID, the record by row, and the
-- old positional rows. A name on the board can carry the realm ("Name-Realm"), so names are compared without it.
local function bareName(s)
  if type(s) ~= "string" or isSecret(s) then return nil end
  return (s:gsub("%-.*$", ""))
end

local function fromRecord(c, info)
  if type(info) ~= "table" then return false end
  local kills, hks, deaths = num(info.killingBlows), num(info.honorableKills), num(info.deaths)
  if kills == nil and hks == nil and deaths == nil then return false end
  c.kills, c.hks, c.deaths = kills, hks, deaths
  return true
end

local function readScore(c)
  local P = _G.C_PvP
  local me = UnitName and bareName(UnitName("player"))
  local guid = _G.UnitGUID and _G.UnitGUID("player")
  if P and P.GetScoreInfoByPlayerGuid and guid and not isSecret(guid) then
    local ok, info = pcall(P.GetScoreInfoByPlayerGuid, guid)
    if ok and fromRecord(c, info) then return end
  end
  local ok, n = pcall(_G.GetNumBattlefieldScores or (P and P.GetNumScores) or function() end)
  n = ok and num(n) or nil
  if not n then return end
  for i = 1, n do
    if P and P.GetScoreInfo then
      local ok1, info = pcall(P.GetScoreInfo, i)
      if ok1 and type(info) == "table" and bareName(info.name) == me and fromRecord(c, info) then return end
    end
    if _G.GetBattlefieldScore then
      local ok2, name, kills, hks, deaths = pcall(_G.GetBattlefieldScore, i)
      if ok2 and bareName(name) == me then
        c.kills, c.hks, c.deaths = num(kills), num(hks), num(deaths)
        return
      end
    end
  end
end

-- The board only fills once it has been asked for.
local function askScore()
  local P = _G.C_PvP
  local ask = _G.RequestBattlefieldScoreData or (P and P.RequestBattlefieldScoreData)
  if ask then pcall(ask) end
end

local function startMatch(name, id)
  local d = db()
  d.current = { bg = id, name = name, began = clock(), complete = false, rp = 0,
                killHonor = 0, objHonor = 0, bonusHonor = 0, otherHonor = 0, hkEvents = 0 }
end

local function perBG(d, c)
  local key = tostring(c.bg or c.name or "?")
  local b = d.perBG[key]
  if not b then
    b = { name = c.name, wins = 0, losses = 0, winHonor = 0, lossHonor = 0, winRp = 0, lossRp = 0, secs = 0, hks = 0 }
    d.perBG[key] = b
  end
  if c.name then b.name = c.name end
  return b
end

-- The match is over and you have left: book it. A match you left before it ended is not counted.
local function finish()
  local d = db()
  local c = d.current
  d.current = nil
  if not c then return end
  roll(d)
  local honor = c.killHonor + c.objHonor + c.bonusHonor + c.otherHonor
  if c.won == nil then
    -- Left before the end: the honor is already in today and this week; say what it was, but keep it out of the averages.
    if honor > 0 or c.rp > 0 then
      d.src.otherHonor, d.src.otherRp = d.src.otherHonor + honor, d.src.otherRp + c.rp
      note("left", honor, c.name or L.HONOR_BG, { rp = c.rp })
      redraw()
    end
    return
  end
  local hks = c.hks or c.hkEvents
  local secs = c.secs or ((c.began and c.ended) and (c.ended - c.began) or nil)
  table.insert(d.log, 1, { when = c.ended or clock(), bg = c.bg, name = c.name, won = c.won, honor = honor, kill = c.killHonor,
    obj = c.objHonor, bonus = c.bonusHonor, rp = c.rp, hks = hks, kb = c.kills, deaths = c.deaths, secs = secs })
  while #d.log > KEEP_LOG do table.remove(d.log) end
  local b = perBG(d, c)
  if c.won then
    b.wins, b.winHonor, b.winRp = b.wins + 1, b.winHonor + honor, b.winRp + c.rp
  else
    b.losses, b.lossHonor, b.lossRp = b.losses + 1, b.lossHonor + honor, b.lossRp + c.rp
  end
  b.secs, b.hks = b.secs + (secs or 0), b.hks + (hks or 0)
  d.src.matchHonor, d.src.matchRp = d.src.matchHonor + honor, d.src.matchRp + c.rp
  note("match", honor, c.name or L.HONOR_BG, { won = c.won, rp = c.rp })
  redraw()
  R2F.Print((c.won and L.HONOR_WON or L.HONOR_LOST):format(c.name or L.HONOR_BG, honor, c.rp))
end

function H.Check()
  local d = db()
  local inside, name, id = inBattleground()
  if not inside then
    if d.current then
      H.CheckRank()         -- the rank points of the end-of-match burst, before the match is booked
      finish()
    end
    return
  end
  if not d.current then startMatch(name, id) end
  local c = d.current
  if c.won == nil then setResult(c, winnerNow()) end
  if c.won ~= nil then readScore(c) end
end

-- PVP_MATCH_COMPLETE(winner, seconds): the real result and match length.
local function onComplete(winner, seconds)
  local d = db()
  if not d.current then H.Check() end
  local c = d.current
  if not c then return end
  c.complete = true
  c.secs = num(seconds)
  setResult(c, num(winner))
  if c.won == nil then setResult(c, winnerNow()) end
  askScore()
  readScore(c)
end

local function onCurrency(currency, _, change, source)
  if num(currency) ~= HONOR_CURRENCY then return end
  change = num(change)
  if change and change > 0 then
    addHonor(change, num(source))
    redraw()
  end
end

-- The game moves the rank and the points into it in two steps when a rank is passed, so for a moment the total reads
-- too high. Look half a second later, once, however many events came.
local settling
local function onFaction()
  if not (_G.C_Timer and _G.C_Timer.After) then
    H.CheckRank()
    redraw()
    return
  end
  if settling then return end
  settling = true
  _G.C_Timer.After(0.5, function()
    settling = false
    if R2F.Gameplay.IsOn("pvpcount") then H.CheckRank() end
    redraw()
  end)
end

local function onTurnIn(questID)
  local Q = _G.C_QuestLog
  local title
  if Q and Q.GetTitleForQuestID and num(questID) then
    local ok, t = pcall(Q.GetTitleForQuestID, questID)
    if ok and type(t) == "string" and not isSecret(t) then title = t end
  end
  lastTurnIn, lastTurnInAt = title or "quest", clock()
  -- The reward can arrive just before this event: what was booked as "something else" a moment ago is the quest's.
  local d = db()
  for _, ch in ipairs(d.changes) do
    if clock() - (ch.when or 0) > TURN_IN_WINDOW then break end
    if ch.cause == "other" and (ch.kind == "honor" or ch.kind == "rp") then
      ch.cause = lastTurnIn
      local from, to = ch.kind == "honor" and "otherHonor" or "otherRp", ch.kind == "honor" and "questHonor" or "questRp"
      d.src[from] = math.max(0, d.src[from] - ch.amount)
      d.src[to] = d.src[to] + ch.amount
    end
  end
  redraw()
end

-- ---------------------------------------------------------------------------
-- The weekly quest, and what the tab shows
-- ---------------------------------------------------------------------------

-- The "Field of Honor" quest in the log: { title, done, honor, rp, text, have, need } or nil. Looked at on demand.
function H.Weekly()
  local Q = _G.C_QuestLog
  if not (Q and Q.GetNumQuestLogEntries and Q.GetInfo) then return nil end
  local ok, n = pcall(Q.GetNumQuestLogEntries)
  n = ok and num(n) or nil
  if not n then return nil end
  for i = 1, n do
    local ok2, info = pcall(Q.GetInfo, i)
    local title = ok2 and type(info) == "table" and info.title
    if type(title) == "string" and not isSecret(title) and not info.isHeader and title:find("Field of Honor", 1, true) then
      local w = { title = title, id = info.questID, honor = 0, rp = 0 }
      if Q.IsComplete then
        local ok3, done = pcall(Q.IsComplete, info.questID)
        w.done = ok3 and done == true
      end
      if Q.GetQuestRewardCurrencies then
        local ok3, list = pcall(Q.GetQuestRewardCurrencies, info.questID)
        if ok3 and type(list) == "table" then
          for _, cur in ipairs(list) do
            if cur.currencyID == HONOR_CURRENCY then w.honor = num(cur.totalRewardAmount) or 0 end
            if cur.currencyID == 3468 then w.rp = num(cur.totalRewardAmount) or 0 end
          end
        end
      end
      if Q.GetQuestObjectives then
        local ok3, list = pcall(Q.GetQuestObjectives, info.questID)
        local o = ok3 and type(list) == "table" and list[1]
        if type(o) == "table" then
          w.text = type(o.text) == "string" and not isSecret(o.text) and o.text or nil
          w.have, w.need = num(o.numFulfilled), num(o.numRequired)
        end
      end
      return w
    end
  end
end

local function avg(sum, n)
  if n and n > 0 then return math.floor(sum / n + 0.5) end
end

-- One row per battleground played, the best honor an hour first: matches, win rate, averages. Averages are nil until
-- H.MIN_MATCHES matches (and, for a win or a loss average, until there is one).
function H.BGRows()
  local rows = {}
  for key, b in pairs(db().perBG) do
    local n = b.wins + b.losses
    local row = { key = key, name = b.name or key, matches = n, wins = b.wins, losses = b.losses,
                  rate = n > 0 and math.floor(b.wins * 100 / n + 0.5) or nil }
    row.enough = n >= H.MIN_MATCHES
    row.winHonor, row.lossHonor = avg(b.winHonor, b.wins), avg(b.lossHonor, b.losses)
    row.winRp, row.lossRp = avg(b.winRp, b.wins), avg(b.lossRp, b.losses)
    if row.enough and b.secs > 0 then row.perHour = math.floor((b.winHonor + b.lossHonor) * 3600 / b.secs + 0.5) end
    rows[#rows + 1] = row
  end
  table.sort(rows, function(a, b)
    if (a.perHour or -1) ~= (b.perHour or -1) then return (a.perHour or -1) > (b.perHour or -1) end
    return a.name < b.name
  end)
  if rows[1] and rows[1].perHour then rows[1].best = true end
  return rows
end

-- Everything the Standing page shows. A value the game cannot give yet is nil.
function H.Summary()
  local d = db()
  roll(d)
  local s = { todayHonor = d.today.honor, todayRp = d.today.rp, weekHonor = d.week.honor, weekRp = d.week.rp,
              earned = d.earned, resetIn = H.ResetIn(), kills = H.LifetimeKills() }
  s.honor, s.honorMax = H.Honor()
  local points, r = H.Points()
  if r then
    s.points, s.rank, s.into, s.need, s.maxRank = points, r.rank, r.earned, r.need, r.max
    s.toNext = r.need and math.max(0, r.need - r.earned) or nil
    s.capRank, s.week = r.cap, r.week
    if r.cap then
      s.capPoints = H.Threshold(r.cap)
      s.room = math.max(0, s.capPoints - points)
      s.atCap = s.room == 0
    end
    s.top = H.TOTALS[H.MAX_RANK]
  end
  s.current = d.current
  s.weekly = H.Weekly()
  local n, paid, rp = 0, 0, 0
  for _, m in ipairs(d.log) do
    n = n + 1
    if (m.rp or 0) > 0 then paid, rp = paid + 1, rp + m.rp end
  end
  s.matches = n
  -- Only matches that paid rank points count (a match at the cap or in Alterac Valley pays none), and three are needed.
  s.perMatchRp = paid >= H.MIN_MATCHES and avg(rp, paid) or nil
  if s.capRank and s.week and s.capRank < (s.maxRank or H.MAX_RANK) then
    s.opensWeek = s.week + (s.maxRank or H.MAX_RANK) - s.capRank   -- the cap rises one rank a week
  end
  return s
end

-- A finished weekly can lift you over a rank: the rank you reach, and how far into the next one. nil if it does not.
function H.Rankup(s)
  local w = s.weekly
  if not (w and w.done and s.points and s.rank) then return end
  local total, r = s.points + (w.rp or 0), 0
  for n = 1, H.MAX_RANK do
    if H.TOTALS[n] and H.TOTALS[n] <= total then r = n end
  end
  if r <= s.rank then return end
  local nextTotal = H.TOTALS[r + 1]
  if not nextTotal then return r end
  return r, total - H.TOTALS[r], nextTotal - H.TOTALS[r]
end

-- The Next box in two parts: what to do, and what it gives.
function H.NextParts(s)
  s = s or H.Summary()
  local w = s.weekly
  if s.current or s.atCap or not (w and w.done) then return H.Next(s), "" end
  local detail = (L.HONOR_TURNIN_DETAIL):format(w.rp, w.honor)
  local r, into, need = H.Rankup(s)
  if r and need then
    detail = detail .. " " .. (L.HONOR_RANKUP):format(r, H.Group(into), H.Group(need), r + 1)
  elseif r then
    detail = detail .. " " .. (L.HONOR_RANKUP_TOP):format(r)
  end
  return (L.HONOR_TURNIN_TITLE):format(w.title), detail
end

-- 12345 -> "12,345"
function H.Group(n)
  local out = tostring(math.floor(n or 0)):reverse():gsub("(%d%d%d)", "%1,"):reverse()
  return (out:gsub("^,", ""))
end

-- The one line on what to do now.
function H.Next(s)
  s = s or H.Summary()
  local w = s.weekly
  if s.current then return (L.HONOR_NEXT_MATCH):format(s.current.name or L.HONOR_BG) end
  if s.atCap then return (L.HONOR_NEXT_CAP):format(s.capPoints or 0) end
  if w and w.done then return (L.HONOR_NEXT_TURNIN):format(w.title, w.rp, w.honor) end
  if w then return (L.HONOR_NEXT_WEEKLY):format(w.title, w.text or "") end
  local best = H.BGRows()[1]
  if best and best.best then return (L.HONOR_NEXT_QUEUE):format(best.name, best.perHour) end
  return L.HONOR_NEXT_PLAY
end

function H.Print()
  local s = H.Summary()
  if not s.rank then R2F.Print(L.HONOR_NODATA) return end
  R2F.Print(L.HONOR_LINE_RANK:format(s.rank, s.into or 0, s.need or 0, s.points or 0))
  if s.capRank then R2F.Print(L.HONOR_LINE_CAP:format(s.capRank, s.capPoints or 0, s.room or 0)) end
  if s.honor then R2F.Print(L.HONOR_LINE_HONOR:format(s.honor, s.honorMax or H.HONOR_CAP, s.todayHonor, s.weekHonor)) end
  R2F.Print(H.Next(s))
  if not R2F.Gameplay.IsOn("pvpcount") then R2F.Print(L.HONOR_OFF) end
end

function H.Reset()
  local d = R2F.Library.cdb.honor
  for k in pairs(d) do d[k] = nil end
  R2F.Library.InitHonor()
  redraw()
  R2F.Print(L.HONOR_RESET)
end

-- Takes rank points that were booked twice off today, this week and the newest "something else" line, and keeps the matches.
function H.Fix(points)
  points = num(points)
  if not points or points <= 0 then R2F.Print(L.HONOR_FIX_USAGE) return end
  local d = db()
  d.today.rp, d.week.rp = math.max(0, d.today.rp - points), math.max(0, d.week.rp - points)
  d.src.otherRp = math.max(0, d.src.otherRp - points)
  for i, ch in ipairs(d.changes) do
    if ch.kind == "rp" and ch.cause == "other" then
      ch.amount = ch.amount - points
      if ch.amount <= 0 then table.remove(d.changes, i) end
      break
    end
  end
  redraw()
  R2F.Print(L.HONOR_FIX_DONE:format(points))
end

R2F.Gameplay.Register({
  key = "pvpcount", group = "auto", title = "HONOR_TITLE", tip = "HONOR_TIP",
  events = {
    PLAYER_ENTERING_WORLD = H.Check,
    ZONE_CHANGED_NEW_AREA = H.Check,
    UPDATE_BATTLEFIELD_STATUS = H.Check,
    UPDATE_BATTLEFIELD_SCORE = H.Check,
    PVP_MATCH_COMPLETE = onComplete,
    CURRENCY_DISPLAY_UPDATE = onCurrency,
    UPDATE_FACTION = onFaction,
    MAJOR_FACTION_RENOWN_LEVEL_CHANGED = onFaction,
    QUEST_TURNED_IN = onTurnIn,
  },
  onToggle = function(on)
    if on then
      H.CheckRank()           -- sets the baseline: points gained while it was off are not counted
      H.Check()
    else
      local d = db()
      d.current = nil
      d.last.points = nil     -- what is earned while it is off is not booked when it comes back on
    end
  end,
})
