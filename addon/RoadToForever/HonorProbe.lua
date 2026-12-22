-- HonorProbe.lua: TEMPORARY read-only probe for the honor tab plan (docs/plans/honor-tab-plan.md, Step 0).
--
-- /r2f honorprobe        prints what the game says about honor, rank points, the weekly cap and the rank table
--                        (one block of chat lines to paste back).
-- /r2f honorprobe watch  starts or stops a live log of the events that change them, so one battleground can be
--                        captured line by line.
--
-- Read-only: getters and event reads only, every call in pcall, secret values never printed. Remove this file (and
-- its .toc line and the DEBUG entry in Core.lua) once Step 0 is answered.

local _, R2F = ...

local Probe = {}
R2F.HonorProbe = Probe

local HONOR_CURRENCY = 1792      -- what VoidHonor reads as Honor (cap 25,000)
local RANK_CURRENCY = 3468       -- "Rank Points", seen as a quest reward (probe 0.99.2)
local RANK_FACTION = 2800        -- "PvP Rank Points" (WarlordRank, ForeverPvPLeaderboards)
local RANK_MAX = 14
local WATCHED = { "CURRENCY_DISPLAY_UPDATE", "UPDATE_FACTION", "MAJOR_FACTION_RENOWN_LEVEL_CHANGED",
                  "PLAYER_PVP_KILLS_CHANGED", "CHAT_MSG_COMBAT_HONOR_GAIN", "PVP_MATCH_COMPLETE",
                  "UPDATE_BATTLEFIELD_STATUS", "QUEST_TURNED_IN" }

local function out(text)
  R2F.Print("honorprobe: " .. text)
end

-- tostring that never touches a secret value.
local function str(v)
  if R2F.Util.isSecret(v) then return "<secret>" end
  if v == nil then return "-" end
  return tostring(v)
end

-- Number and string fields of a table as "key=value", sorted, so a returned record can be read whole.
local function fields(t)
  if type(t) ~= "table" then return str(t) end
  local keys = {}
  for k, v in pairs(t) do
    local tv = type(v)
    if tv == "number" or tv == "string" or tv == "boolean" then keys[#keys + 1] = tostring(k) end
  end
  table.sort(keys)
  local parts = {}
  for _, k in ipairs(keys) do parts[#parts + 1] = k .. "=" .. str(t[k]) end
  return #parts > 0 and table.concat(parts, " ") or "(no readable fields)"
end

-- Calls fn(...) and returns the results, or nil and the error text.
local function try(fn, ...)
  if type(fn) ~= "function" then return nil, "no such function" end
  local res = { pcall(fn, ...) }
  if not res[1] then return nil, tostring(res[2]) end
  return unpack(res, 2)
end

local function currency(id)
  local C = _G.C_CurrencyInfo
  if not (C and C.GetCurrencyInfo) then out("currency: no C_CurrencyInfo.GetCurrencyInfo") return end
  local info, err = try(C.GetCurrencyInfo, id)
  if info == nil then out("currency " .. id .. ": nothing (" .. str(err) .. ")") return end
  out("currency " .. id .. ": " .. fields(info))
end

-- Every currency in the list whose name looks PvP-related, with its id when the link gives one.
local function currencyList()
  local C = _G.C_CurrencyInfo
  if not (C and C.GetCurrencyListSize and C.GetCurrencyListInfo) then out("currency list: not available") return end
  local n = try(C.GetCurrencyListSize)
  if type(n) ~= "number" then out("currency list: no size") return end
  local found = 0
  for i = 1, n do
    local info = try(C.GetCurrencyListInfo, i)
    local name = type(info) == "table" and info.name
    if type(name) == "string" and not R2F.Util.isSecret(name) then
      local low = name:lower()
      if low:find("honor") or low:find("rank") or low:find("conquest") or low:find("pvp") or low:find("mark") then
        local id
        if C.GetCurrencyListLink and C.GetCurrencyIDFromLink then
          local link = try(C.GetCurrencyListLink, i)
          if link then id = try(C.GetCurrencyIDFromLink, link) end
        end
        found = found + 1
        out("currency list #" .. i .. " id=" .. str(id) .. " " .. fields(info))
      end
    end
  end
  if found == 0 then out("currency list: " .. n .. " entries, none with honor / rank / conquest / pvp / mark in the name") end
end

local function rankFaction()
  local CM = _G.C_MajorFactions
  if type(CM) ~= "table" then out("rank faction " .. RANK_FACTION .. ": no C_MajorFactions") return end
  for _, fn in ipairs({ "GetMajorFactionProgressionInfo", "GetMajorFactionData", "GetCurrentRenownLevel" }) do
    if type(CM[fn]) == "function" then
      local v, err = try(CM[fn], RANK_FACTION)
      out("C_MajorFactions." .. fn .. ": " .. (v ~= nil and fields(v) or ("nothing (" .. str(err) .. ")")))
    else
      out("C_MajorFactions." .. fn .. ": missing")
    end
  end
  local list = {}
  if type(CM.GetTotalReputationForRenownLevel) == "function" then
    for rank = 1, RANK_MAX do
      list[#list + 1] = rank .. "=" .. str(try(CM.GetTotalReputationForRenownLevel, RANK_FACTION, rank))
    end
    out("rank table (total points to reach each rank): " .. table.concat(list, " "))
  else
    out("rank table: GetTotalReputationForRenownLevel missing")
  end
  local R = _G.C_Reputation
  if R and R.GetFactionDataByID then
    local d = try(R.GetFactionDataByID, RANK_FACTION)
    out("C_Reputation.GetFactionDataByID: " .. (d ~= nil and fields(d) or "nothing"))
  end
end

local function weekly()
  local D = _G.C_DateAndTime
  if D and D.GetSecondsUntilWeeklyReset then
    out("seconds until weekly reset: " .. str(try(D.GetSecondsUntilWeeklyReset)))
  else
    out("weekly reset: no C_DateAndTime.GetSecondsUntilWeeklyReset")
  end
  if _G.GetServerTime then out("server time: " .. str(try(_G.GetServerTime))) end
end

-- Older honor getters, in case this client still has them.
local function classic()
  local names = { "GetPVPLifetimeStats", "GetPVPSessionStats", "GetPVPYesterdayStats", "GetPVPThisWeekStats",
                  "GetPVPLastWeekStats", "UnitPVPRank", "GetPVPRankProgress", "GetHonorCurrency", "GetArenaCurrency" }
  for _, name in ipairs(names) do
    local fn = _G[name]
    if type(fn) == "function" then
      local res = { pcall(fn, name == "UnitPVPRank" and "player" or nil) }
      local parts = {}
      for i = 2, #res do parts[#parts + 1] = str(res[i]) end
      out(name .. ": " .. (res[1] and table.concat(parts, ", ") or ("error " .. str(res[2]))))
    else
      out(name .. ": missing")
    end
  end
end

local function where()
  local name, kind, mapId
  if _G.GetInstanceInfo then
    local a, b, _, _, _, _, _, id = try(_G.GetInstanceInfo)
    name, kind, mapId = a, b, id
  end
  out("here: " .. str(name) .. " type=" .. str(kind) .. " instanceMapId=" .. str(mapId) ..
      " side=" .. str(_G.UnitFactionGroup and (UnitFactionGroup("player"))) ..
      " level=" .. str(_G.UnitLevel and UnitLevel("player")))
end

-- What one quest pays and asks, by quest id (nothing here selects a quest or changes the log): currencies, reputation
-- (the major-faction rewards are where rank points would show), money, experience and the objective texts.
function Probe.QuestRewards(questID)
  local Q = _G.C_QuestLog
  if not (Q and questID) then return end
  local function line(label, value)
    if value ~= nil then out("  " .. label .. ": " .. value) end
  end
  local function list(t)
    if type(t) ~= "table" then return nil end
    local parts = {}
    for i, entry in ipairs(t) do parts[#parts + 1] = "[" .. i .. "] " .. fields(entry) end
    return #parts > 0 and table.concat(parts, " ") or "(none)"
  end
  if Q.GetQuestRewardCurrencies then line("currencies", list(try(Q.GetQuestRewardCurrencies, questID)) or "-") end
  if Q.GetQuestLogMajorFactionReputationRewards then
    line("major faction rewards", list(try(Q.GetQuestLogMajorFactionReputationRewards, questID)) or "-")
  end
  if _G.GetQuestLogRewardMoney then line("money", str(try(_G.GetQuestLogRewardMoney, questID))) end
  if _G.GetQuestLogRewardXP then line("xp", str(try(_G.GetQuestLogRewardXP, questID))) end
  if Q.GetQuestObjectives then
    local objectives = try(Q.GetQuestObjectives, questID)
    local text = list(objectives)
    line("objectives", text or "-")
  end
  if Q.GetQuestTagInfo then line("tag", fields(try(Q.GetQuestTagInfo, questID)) or "-") end
  if Q.IsComplete then line("complete", str(try(Q.IsComplete, questID))) end
end

-- Quest log entries that look PvP-related, with their ids and what each one pays.
local function quests()
  local Q = _G.C_QuestLog
  if not (Q and Q.GetNumQuestLogEntries and Q.GetInfo) then out("quests: no C_QuestLog") return end
  local n = try(Q.GetNumQuestLogEntries)
  if type(n) ~= "number" then out("quests: no count") return end
  local found = 0
  for i = 1, n do
    local info = try(Q.GetInfo, i)
    local title = type(info) == "table" and info.title
    if type(title) == "string" and not R2F.Util.isSecret(title) and not info.isHeader then
      local low = title:lower()
      if low:find("honor") or low:find("battle") or low:find("warsong") or low:find("arathi") or low:find("alterac")
         or low:find("pvp") or low:find("field") then
        found = found + 1
        out("quest " .. str(info.questID) .. ": " .. title)
        Probe.QuestRewards(info.questID)
      end
    end
  end
  if found == 0 then out("quests: no PvP-looking quest in the log") end
end

-- /r2f debug honorprobe score: what this client offers for the scoreboard, so killing blows and deaths can be read.
local function score()
  local P = _G.C_PvP
  for _, name in ipairs({ "GetNumBattlefieldScores", "GetBattlefieldScore", "RequestBattlefieldScoreData",
                          "GetBattlefieldWinner" }) do
    out("score: " .. name .. (type(_G[name]) == "function" and " exists" or " missing"))
  end
  for _, name in ipairs({ "GetScoreInfo", "GetScoreInfoByPlayerGuid", "GetNumScores", "RequestBattlefieldScoreData" }) do
    out("score: C_PvP." .. name .. ((P and type(P[name]) == "function") and " exists" or " missing"))
  end
  local guid = _G.UnitGUID and _G.UnitGUID("player")
  if P and P.GetScoreInfoByPlayerGuid and guid then
    out("score: by guid " .. fields(try(P.GetScoreInfoByPlayerGuid, guid)))
  end
  local n = try(_G.GetNumBattlefieldScores or (P and P.GetNumScores))
  out("score: rows " .. str(n))
  if type(n) == "number" then
    for i = 1, math.min(n, 3) do
      if P and P.GetScoreInfo then out("score: C_PvP row " .. i .. " " .. fields(try(P.GetScoreInfo, i))) end
      if _G.GetBattlefieldScore then
        out("score: old row " .. i .. " " .. table.concat({ str(select(1, try(_G.GetBattlefieldScore, i))),
          str(select(2, try(_G.GetBattlefieldScore, i))), str(select(3, try(_G.GetBattlefieldScore, i))),
          str(select(4, try(_G.GetBattlefieldScore, i))), str(select(5, try(_G.GetBattlefieldScore, i))) }, " "))
      end
    end
  end
  out("score: ask at the end of a match, with the scoreboard open or after PVP_MATCH_COMPLETE")
end

function Probe.Run()
  out("start (rank faction " .. RANK_FACTION .. ", honor currency " .. HONOR_CURRENCY ..
      ", rank currency " .. RANK_CURRENCY .. ")")
  where()
  currency(HONOR_CURRENCY)
  currency(RANK_CURRENCY)
  currencyList()
  rankFaction()
  weekly()
  classic()
  quests()
  out("done. For a match: /r2f honorprobe watch, play it, then /r2f honorprobe watch again to stop.")
end

local frame, watching
local function onEvent(_, event, a, b, c, d, e)
  local parts = {}
  for _, v in ipairs({ a, b, c, d, e }) do
    if v ~= nil then parts[#parts + 1] = str(v) end
  end
  local line = event .. (#parts > 0 and (" " .. table.concat(parts, " ")) or "")
  -- Honor and rank at the moment of the event, so a gain can be read off two lines.
  local C, CM = _G.C_CurrencyInfo, _G.C_MajorFactions
  local honor = C and C.GetCurrencyInfo and try(C.GetCurrencyInfo, HONOR_CURRENCY)
  local rank = CM and CM.GetMajorFactionProgressionInfo and try(CM.GetMajorFactionProgressionInfo, RANK_FACTION)
  local points = C and C.GetCurrencyInfo and try(C.GetCurrencyInfo, RANK_CURRENCY)
  if type(honor) == "table" then line = line .. " | honor=" .. str(honor.quantity) end
  if type(points) == "table" then
    line = line .. " | rankcur=" .. str(points.quantity) .. " wk=" .. str(points.quantityEarnedThisWeek) ..
           "/" .. str(points.maxWeeklyQuantity) .. " tot=" .. str(points.totalEarned)
  end
  if type(rank) == "table" then
    line = line .. " | rank=" .. str(rank.renownLevel) .. " pts=" .. str(rank.renownReputationEarned)
  end
  out("watch " .. line)
end

function Probe.Watch()
  if not _G.CreateFrame then return end
  if not frame then
    frame = CreateFrame("Frame")
    frame:SetScript("OnEvent", onEvent)
  end
  watching = not watching
  for _, event in ipairs(WATCHED) do
    -- An event this client does not know is skipped, not an error.
    pcall(watching and frame.RegisterEvent or frame.UnregisterEvent, frame, event)
  end
  out(watching and "watching honor and rank events, run the command again to stop" or "stopped watching")
end

function Probe.Command(arg)
  if arg and arg:find("^watch") then Probe.Watch()
  elseif arg and arg:find("^score") then score()
  else Probe.Run() end
end
