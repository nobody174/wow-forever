-- Core.lua: events, slash commands, key bindings, init.
--
-- Event order on login: ADDON_LOADED (our SavedVariables are readable from
-- here on) -> PLAYER_LOGIN (UnitClass is reliable from here on). The main
-- window is only built when first opened, after both.

local ADDON_NAME, R2F = ...
local L = R2F.L

local events = CreateFrame("Frame")
local handlers = {}

handlers.ADDON_LOADED = function(name)
  if name ~= ADDON_NAME then return end
  R2F.Library.Init()
  R2F.Theme.Init()
  events:UnregisterEvent("ADDON_LOADED")
end

handlers.PLAYER_LOGIN = function()
  R2F.playerClass = select(2, UnitClass("player"))
  -- BiZMe! prices: drop the other regions' and faction's tables (only this player's market is ever read).
  R2F.BiZMe.KeepOwnMarket()
  if R2F.Library.newLookNotice then
    R2F.Library.newLookNotice = nil
    R2F.Print(R2F.L.THEME_NEW_LOOK)
  end
  -- The macros that ship inside the addon (MacroData.lua) go into the library first.
  R2F.Bundle.Run()
  R2F.Talents.RegisterShare()
  -- An import on another character updated the shared library but not this
  -- character's macros; catch up now (combat-safe: queued if in combat,
  -- e.g. after a /reload mid-fight).
  R2F.Macros.SyncOnLogin()
  -- Minimap button. At PLAYER_LOGIN every other (non-load-on-demand)
  -- addon has loaded, so Minimap.Init can see whether one of them brought
  -- LibDBIcon.
  R2F.Minimap.Init()
  R2F.Stance.Init()
  R2F.Ammo.Init()
  R2F.Repair.Init()
  R2F.Pet.Init()
  R2F.Aspect.Init()
  R2F.Maelstrom.Init()
  R2F.Imbue.Init()
  R2F.Clearcasting.Init()
  R2F.Timers.Init()
  R2F.Rested.Init()
  R2F.CombatBanner.Init()
  R2F.Tracking.Init()
  R2F.Buffs.Init()
  R2F.Gameplay.InitCharacters()
  R2F.Gameplay.Init()
  R2F.Bags.Init()
  -- The very first login: open Home once with a short welcome (not in a fight: it waits for the next login).
  local st = R2F.Library.db.settings
  if st.welcomed == false and not R2F.InCombat() then
    st.welcomed = true
    R2F.ShowWelcome()
    -- A brand new character's first seconds in the world can close windows again (seen on a fresh character: the
    -- window did not stay open). Look once more shortly after and put the welcome back if it is gone.
    if C_Timer and C_Timer.After then
      C_Timer.After(3, function()
        if not R2F.MainWindow.IsShown() and not R2F.InCombat() then R2F.ShowWelcome(true) end
      end)
    end
  end
end

-- Opens Home with the welcome words. `quiet` skips the chat line (the second look).
function R2F.ShowWelcome(quiet)
  R2F.MainWindow.Show("home")
  R2F.Home.Welcome()
  if not quiet then R2F.Print(R2F.L.WELCOME_CHAT) end
end

-- Combat: grey out the Import / Tidy up buttons, show "In combat" (drags are
-- refused inside Macros.Ensure itself).
-- The flag matters: InCombatLockdown() is still false during this event.
handlers.PLAYER_REGEN_DISABLED = function()
  R2F.inCombat = true
  -- Talent learning stops at once, mid-run; the flag above is already
  -- set, so no further LearnTalent goes out.
  R2F.Talents.OnCombat()
  R2F.MainWindow.SetCombat()
  R2F.ImportFrame.SetCombat(true)
  R2F.Settings.SetCombat()
  if R2F.GameplayTab and R2F.GameplayTab.Refresh then R2F.GameplayTab.Refresh() end
  if R2F.SetupTab and R2F.SetupTab.Refresh then R2F.SetupTab.Refresh() end
end

-- PLAYER_REGEN_ENABLED fires after the lockdown has lifted, so queued macro
-- writes are safe to run here.
handlers.PLAYER_REGEN_ENABLED = function()
  R2F.inCombat = false
  R2F.Macros.RunQueue()
  R2F.Bags.OnRegen()
  R2F.MainWindow.SetCombat()
  R2F.ImportFrame.SetCombat(false)
  R2F.Settings.SetCombat()
  if R2F.GameplayTab and R2F.GameplayTab.Refresh then R2F.GameplayTab.Refresh() end
  if R2F.SetupTab and R2F.SetupTab.Refresh then R2F.SetupTab.Refresh() end
end

-- Slot counter, markers and the Home counts; no-ops while the window is closed.
-- Talent loadouts shared by a group member (Talents.lua).
handlers.CHAT_MSG_ADDON = function(...) R2F.Talents.OnAddonMessage(...) end

handlers.UPDATE_MACROS = function() R2F.MainWindow.RequestRefresh() end
handlers.ACTIONBAR_SLOT_CHANGED = function() R2F.MainWindow.RequestRefresh() end
-- Newly learned spells: icons and "Learn later" states change. Forever has only
-- LEARNED_SPELL_IN_SKILL_LINE (the old LEARNED_SPELL_IN_TAB was renamed, and registering the old name
-- is an error there), older clients only the old one; whichever exists is registered below.
handlers.LEARNED_SPELL_IN_TAB = function()
  R2F.MainWindow.RequestRefresh()
  R2F.Ranks.OnLearned()
end
handlers.LEARNED_SPELL_IN_SKILL_LINE = handlers.LEARNED_SPELL_IN_TAB
-- A new spell rank can raise the ranks in the macros the addon made (Ranks.lua, 16).
handlers.SPELLS_CHANGED = function() R2F.Ranks.OnLearned() end
-- Talent points spent (here or in Blizzard's talent window) or gained on a
-- level-up: Home's free-points line and the Talents tab's preview.
-- CHARACTER_POINTS_CHANGED is the server's answer to a learned point
-- (or the player's click in Blizzard's window); the engine checks it first, then
-- the tab redraws.
handlers.CHARACTER_POINTS_CHANGED = function()
  R2F.Talents.OnPointsChanged()
  R2F.TalentPanel.TalentsChanged()
  R2F.MainWindow.RequestRefresh()
end
-- WoW Forever stores talents as a trait config: applying talents in
-- Blizzard's window fires TRAIT_CONFIG_UPDATED (WeakAuras Forever listens to
-- it for the same reason), and CHARACTER_POINTS_CHANGED may not fire there,
-- so both run the same handler.
handlers.TRAIT_CONFIG_UPDATED = handlers.CHARACTER_POINTS_CHANGED
-- The trait currency (= the free talent points on Forever) changing,
-- e.g. after an applied point. Same handler: the engine only re-reads the
-- game on it (no event is trusted alone), and Home / the tab redraw.
handlers.TRAIT_TREE_CURRENCY_INFO_UPDATED = handlers.CHARACTER_POINTS_CHANGED
-- The server refusing a trait commit (retail's event; args:
-- configID). Settles the "traits" point in flight at once instead of after
-- the timeout.
handlers.CONFIG_COMMIT_FAILED = function(configID)
  R2F.Talents.OnCommitFailed(configID)
  R2F.MainWindow.RequestRefresh()
end
handlers.PLAYER_LEVEL_UP = function()
  R2F.MainWindow.RequestRefresh()
end
-- Professions: the game only lists recipes while a profession window
-- is open. Most professions use the trade skill window; Enchanting (and Beast
-- Training) used the older "craft" window in Classic. Opening one only adds our Export button; the
-- window is read when the player presses it (Professions.Export), never on open.
handlers.TRADE_SKILL_SHOW = function() R2F.Professions.OnShow("trade") end
handlers.CRAFT_SHOW = function() R2F.Professions.OnShow("craft") end
-- A CVar changed (/console, Blizzard's options, another addon, or our own
-- Quick settings): redraw the Quick settings boxes from the live values. They
-- are also re-read every time Tweaks > Game opens, so a client without this
-- event only loses the live update while that page is already showing.
handlers.CVAR_UPDATE = function() R2F.Settings.RequestRefresh() end
-- The game refusing a protected call from an addon (args: addon name,
-- function). Only ours matters; for LearnTalent it switches addon learning off for the session.
local function actionBlocked(addon, fn)
  if addon == ADDON_NAME then R2F.Talents.OnActionBlocked(fn) end
end
handlers.ADDON_ACTION_FORBIDDEN = actionBlocked
handlers.ADDON_ACTION_BLOCKED = actionBlocked

events:SetScript("OnEvent", function(_, event, ...)
  local fn = handlers[event]
  if fn then fn(...) end
end)
for event in pairs(handlers) do
  -- pcall: an event this client doesn't have (e.g. LEARNED_SPELL_IN_TAB is
  -- renamed in some clients) must not stop the rest from registering.
  pcall(events.RegisterEvent, events, event)
end

-- Key bindings (Bindings.xml calls these; labels are in Locale.lua).
-- Bindings.xml runs its Lua as plain (insecure) code on key press, which is
-- fine here: opening our own non-secure frames is allowed in combat, and
-- nothing in these calls writes a macro.
-- * Toggle Road to Forever: the main window on the tab used last (= /r2f).
-- * Open Macros / Open Talents: the main window on that tab, or close it if
--   that tab is already showing, like Blizzard's Spellbook / Talents keys.
R2F.Bindings = {
  Toggle = function() R2F.MainWindow.Toggle() end,
  OpenMacros = function() R2F.MainWindow.Toggle("macros") end,
  OpenTalents = function() R2F.MainWindow.Toggle("talents") end,
}

-- Slash commands. /r2f macros, /r2f talents and /r2ft OPEN their tab
-- (typing one never hides what you asked for); /r2f with nothing after it
-- toggles, like the minimap button's left-click and the Toggle key.
-- /r2f import still works: Macros tab + Import window.
local function printHelp()
  -- The setup lines are for characters that have a setup (and its Edit Mode layout): nobody else is shown them.
  local showSetup = R2F.Setup and R2F.Setup.AvailableHere()
  for _, line in ipairs(L.HELP_LINES) do
    if showSetup or not line:find("^/r2f setup") then R2F.Print(line) end
  end
end

local COMMANDS = {
  honor = function() R2F.Honor.Print() end,
  ["honor reset"] = function() R2F.Honor.Reset() end,
  av = function() R2F.AlteracValley.Print() end,
  ["av reset"] = function() R2F.AlteracValley.Reset() end,
  [""] = function() R2F.MainWindow.Toggle() end,
  open = function() R2F.MainWindow.Show() end,
  macros = function() R2F.MainWindow.Show("macros") end,
  talents = function() R2F.MainWindow.Show("talents") end,
  bizme = function() R2F.MainWindow.Show("bizme") end,
  biz = function() R2F.MainWindow.Show("bizme") end,
  settings = function() R2F.MainWindow.Show("settings") end,
  gameplay = function() R2F.MainWindow.Show("gameplay") end,
  reminders = function() R2F.MainWindow.Show("gameplay") end,   -- the tab's former name
  move = function() R2F.Reminders.EditToggle() end,                -- arrange the on-screen reminders
  welcome = function() R2F.ShowWelcome() end,                    -- the first-login welcome again, on request
  -- Waypoint arrow
  way = function() R2F.Print(L.NAV_WAY_USAGE) end,
  clear = function() if not R2F.Nav.Clear() then R2F.Print(L.NAV_NONE) end end,
  copychat = function() R2F.CopyChat.Command() end,
  ammo = function() R2F.Ammo.ToggleShown() end,
  ["ammo lock"] = function() R2F.Ammo.ToggleLock() end,
  repair = function() R2F.Repair.ToggleShown() end,
  ["repair lock"] = function() R2F.Repair.ToggleLock() end,
  pet = function() R2F.Pet.ToggleShown() end,
  ["pet lock"] = function() R2F.Pet.ToggleLock() end,
  aspect = function() R2F.Aspect.ToggleShown() end,
  ["aspect lock"] = function() R2F.Aspect.ToggleLock() end,
  maelstrom = function() R2F.Maelstrom.ToggleShown() end,
  ["maelstrom lock"] = function() R2F.Maelstrom.ToggleLock() end,
  clearcasting = function() R2F.Clearcasting.ToggleShown() end,
  ["clearcasting lock"] = function() R2F.Clearcasting.ToggleLock() end,
  imbue = function() R2F.Imbue.ToggleShown() end,
  ["imbue lock"] = function() R2F.Imbue.ToggleLock() end,
  rested = function() R2F.Rested.ToggleShown() end,
  minimap = function() R2F.Minimap.ToggleHidden() end,
  stance = function() R2F.Stance.ToggleShown() end,
  ["stance lock"] = function() R2F.Stance.ToggleLock() end,
  help = printHelp,
  import = function()
    R2F.MainWindow.Show("macros")
    R2F.ImportFrame.Show()
  end,
  -- Read-only, so these work in combat.
  copybuild = function() R2F.Talents.CopyMyBuild() end,
  talentcheck = function() R2F.Talents.Check() end,
  profs = function() R2F.Professions.Export() end,
  professions = function() R2F.Professions.Export() end,
}

-- Troubleshooting tools: "/r2f debug <tool>". Each prints what the addon sees, so a bug report
-- can show it. They are also accepted without "debug" (the names they had before).
local DEBUG = {
  ranks = function() R2F.Ranks.Print() end,
  rank = function(arg) R2F.Ranks.Debug(arg) end,
  bags = function() R2F.Bags.Report() end,
  profs = function() R2F.Professions.Debug() end,
  auras = function() R2F.Diag.Auras() end,
  reactlog = function() R2F.Gameplay.PrintReactLog() end,
  gossip = function() R2F.Gameplay.PrintGossip() end,
  who = function() R2F.Gameplay.PrintWho() end,
  here = function() R2F.Waypoint.Here() end,
  traits = function() R2F.Talents.DebugTraits() end,
  talentdump = function() R2F.Diag.TalentDump() end,
  timers = function() R2F.Timers.Debug() end,
  maelstrom = function() R2F.Maelstrom.Debug() end,
  clearcasting = function() R2F.Clearcasting.Debug() end,
  bars = function() R2F.ActionBars.Debug() end,
  corpse = function() R2F.Nav.DebugCorpse() end,
  honorprobe = function(arg) R2F.HonorProbe.Command(arg) end,
}
local DEBUG_ALIASES = { rankdebug = "rank", profdebug = "profs" }
R2F.DEBUG = DEBUG

local function printDebugHelp()
  for _, line in ipairs(L.DEBUG_LINES) do R2F.Print(line) end
end

-- The line was lower-cased; give a spell name its capitals back (lookups ignore case anyway).
local function titleCase(s)
  return (s:gsub("(%a)([%w']*)", function(c, rest) return c:upper() .. rest end))
end

-- Runs a debug tool if `name` is one (or an old alias). Returns true if it was.
local function runDebug(name, arg)
  name = DEBUG_ALIASES[name] or name
  local fn = DEBUG[name]
  if not fn then return false end
  fn(name == "rank" and titleCase(arg or "") or arg)
  return true
end
R2F.COMMANDS = COMMANDS

-- SLASH_R2F1 / SLASH_R2FT1 and the R2F / R2FT fields in SlashCmdList are the
-- WoW API's way to register a command; with R2F, R2FDB, R2FCharDB, the
-- binding labels and the R2F-prefixed frame names they are the only globals.
_G.SLASH_R2F1 = "/r2f"
SlashCmdList.R2F = function(msg)
  -- "/r2f way Zone x y label": keep the capitals the player typed for the arrow's label.
  local wayRest = (msg or ""):match("^%s*[Ww][Aa][Yy]%s+(.*)$")
  if wayRest then R2F.Nav.WayCommand(wayRest) return end
  msg = (msg or ""):lower():gsub("^%s+", ""):gsub("%s+$", "")
  local fn = COMMANDS[msg]
  local chatArg = msg:match("^copychat%s+(%d+)$")
  local word, rest = msg:match("^(%S+)%s*(.*)$")
  if fn then
    fn()
  elseif chatArg then
    R2F.CopyChat.Command(chatArg)
  elseif word == "debug" then
    local tool, arg = rest:match("^(%S+)%s*(.*)$")
    if not tool then
      printDebugHelp()
    elseif not runDebug(tool, arg) then
      R2F.Print(L.UNKNOWN_DEBUG:format(tool))
    end
  elseif word == "setup" then
    -- /r2f setup hunter   |   /r2f setup undo   |   /r2f setup (your class)
    local which = rest ~= "" and rest or (R2F.Setup.ForClass() and R2F.Setup.ForClass().key) or ""
    if which == "undo" then R2F.Setup.Undo() elseif which == "show" then R2F.Setup.ToggleShow() else R2F.Setup.Run(which) end
  elseif word == "honor" and rest:match("^fix") then
    R2F.Honor.Fix(tonumber(rest:match("^fix%s+(%d+)$")))   -- /r2f honor fix 600
  elseif word == "general" then
    R2F.General.Command(rest)
  elseif not (word and runDebug(word, rest)) then
    R2F.Print(L.UNKNOWN_COMMAND:format(msg))
  end
end

-- /bizway (the waypoint arrow; Nav.WayCommand reads every form).
_G.SLASH_R2FWAY1 = "/bizway"
SlashCmdList.R2FWAY = function(msg) R2F.Nav.WayCommand(msg) end

-- "/way" is what coordinate links on the web use. Take it only when no other addon (TomTom, ...) has it,
-- checked at login after every addon has loaded.
do
  local f = CreateFrame("Frame")
  f:RegisterEvent("PLAYER_LOGIN")
  f:SetScript("OnEvent", function()
    for k, v in pairs(_G) do
      if type(k) == "string" and k:find("^SLASH_") and v == "/way" and k ~= "SLASH_R2FWAY2" then return end
    end
    _G.SLASH_R2FWAY2 = "/way"
  end)
end

_G.SLASH_R2FT1 = "/r2ft"
SlashCmdList.R2FT = function() R2F.MainWindow.Show("talents") end
