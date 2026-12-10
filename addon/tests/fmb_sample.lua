-- fmb_sample.lua: a trimmed stand-in for ForeverMyBIS 0.2.75's global (ForeverMyBis), for the BiZMe! tests.
-- Shapes follow FMB's generated data (Data/Items.lua, Data/Specs.lua, Data/Loadouts.lua) and Core.lua's functions;
-- item records 744, 720, 10800 and 10802 are copied from FMB 0.2.75, the rest are made up in the same shape.
-- Not shipped (tests/ is outside the release tree). Loaded by run_tests.py as: FMB_SAMPLE() -> sets ForeverMyBis.
function FMB_SAMPLE()
  local ns = {}
  ns.VERSION = "0.2.75"
  ns.meta = { version = "0.2.75", build = "1.60.1.71346", minLevel = 10, maxLevel = 60 }
  ns.state = { level = 48, classId = "druid", specId = "druid-feral", specSource = "talents", faction = "alliance" }
  ns.slots = { { key = "head", inv = 1 }, { key = "wrist", inv = 9 }, { key = "back", inv = 15 },
    { key = "hands", inv = 10 }, { key = "trinket1", inv = 13 }, { key = "trinket2", inv = 14 } }
  ns.dungeons = {
    ["Sunken Temple"] = { m = 1435, z = "Swamp of Sorrows", x = 77.3, y = 35.9 },
    ["Molten Core"] = { m = 1427, z = "Searing Gorge", x = 32, y = 94.8 },
  }
  ns.items = {
    -- real (FMB 0.2.75)
    [744] = { n = "Thunderbrew's Boot Flask", q = 2, i = 44, r = 40, s = "trinket", so = { { k = "q", q = 53, lv = 40, g = 239, f = "a" } },
      f = "alliance", b = "bop", ql = { { m = 1436, z = "Westfall", x = 44.6, y = 80.2, l = "Grimbooze Thunderbrew", q = "Sweet Amber", f = "alliance" } } },
    [720] = { n = "Brawler Gloves", q = 3, i = 28, r = 23, s = "hands", am = "l", so = { { k = "w" } }, b = "boe" },
    [10800] = { n = "Darkwater Bracers", q = 3, i = 52, r = 47, s = "wrist", am = "l", so = { { k = "d", n = 8580, w = 56 } }, b = "bop", dz = { "Sunken Temple" } },
    [10802] = { n = "Wingveil Cloak", q = 2, i = 52, r = 47, s = "back", so = { { k = "d", n = 5708, w = 56 } }, b = "bop", dz = { "Sunken Temple" } },
    -- made up, same shape
    [90001] = { n = "Raid Helm", q = 4, i = 66, r = 46, s = "head", so = { { k = "d", n = 1 } }, b = "bop", dz = { "Molten Core" } },
    [90002] = { n = "Rep Helm", q = 3, i = 50, r = 45, s = "head", so = { { k = "r" } }, b = "bop" },
    [90003] = { n = "Dungeon Quest Helm", q = 3, i = 48, r = 44, s = "head", so = { { k = "q", q = 9003, lv = 44, t = "d" } }, b = "bop" },
    [90004] = { n = "Route Quest Helm", q = 2, i = 46, r = 42, s = "head", so = { { k = "q", q = 9004, lv = 45 } }, b = "bop",
      ql = { { m = 1435, z = "Swamp of Sorrows", x = 50, y = 50, l = "Someone", q = "Route Quest" } } },
    [90005] = { n = "Too High Helm", q = 3, i = 58, r = 55, s = "head", so = { { k = "q", q = 9005, lv = 55 } }, b = "bop" },
    [90006] = { n = "Old Helm", q = 2, i = 30, r = 25, s = "head", so = { { k = "v" } }, b = "bop" },
    [90007] = { n = "AH Gloves", q = 2, i = 45, r = 40, s = "hands", so = { { k = "w" } }, b = "boe" },
    [90008] = { n = "Bag Trinket", q = 2, i = 45, r = 40, s = "trinket", so = { { k = "w" } }, b = "bop" },
    [90009] = { n = "Horde Trinket", q = 3, i = 50, r = 40, s = "trinket", f = "horde", so = { { k = "q", q = 9009 } }, b = "bop" },
  }
  -- the entry FMB shows per slot at level 48: p = pick, c = candidates, best first
  local entries = {
    head = { l = 48, p = 90001, c = { { 90001, 40 }, { 90005, 35 }, { 90002, 30 }, { 90003, 25 }, { 90004, 20 }, { 90006, 10 } } },
    wrist = { l = 48, p = 10800, c = { { 10800, 20 } } },
    back = { l = 48, p = 10802, c = { { 10802, 15 } } },
    hands = { l = 48, p = 90007, c = { { 90007, 22 }, { 720, 12 } } },
    trinket1 = { l = 48, p = 90009, c = { { 90009, 30 }, { 744, 20 }, { 90008, 18 } } },
    trinket2 = { l = 48, p = 90009, c = { { 90009, 30 }, { 744, 20 }, { 90008, 18 } } },
  }
  ns.worn = { head = 90006, back = 10802, trinket1 = 744 }
  ns.bags = { [90008] = true }
  ns.calls = {}
  function ns.MilestoneLevel(m, level) return m == "now" and level or tonumber(m) end
  -- ns.future = { [level] = { slotKey = entry } }: lists for later levels (the carry rule looks ahead); off by default
  function ns.SlotEntry(specId, faction, slotKey, level)
    ns.calls[#ns.calls + 1] = { specId, faction, slotKey, level }
    local f = ns.future and ns.future[level]
    if f and f[slotKey] then return f[slotKey] end
    return entries[slotKey]
  end
  function ns.EquippedId(slotKey) return ns.worn[slotKey] end
  function ns.HaveItem(id) return ns.bags[id] == true end
  function ns.IsOpenRaidGear(id) return id == 90001 end
  ForeverMyBis = ns
  return ns
end
