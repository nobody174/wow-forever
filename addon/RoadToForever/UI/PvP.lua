-- UI/PvP.lua: the PvP tab. Alterac Valley numbers for this character (AlteracValley.lua keeps them): the totals, the
-- way to Exalted and the last matches. Read-only apart from the counter's own on/off box.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local Tab = {}
R2F.PvPTab = Tab

local W, ROW_H, ROWS = 622, 18, 10
local LEFT = { "MATCHES", "WINS", "LOSSES", "RATE", "GAINED" }
local RIGHT = { "WINAVG", "LOSSAVG", "REP", "LEFT", "MATCHESLEFT" }
local COLS = { { "WHEN", 0, 130 }, { "RESULT", 136, 60 }, { "REP", 200, 90 }, { "TIME", 296, 90 },
               { "KB", 390, 80 }, { "HK", 474, 80 }, { "DEATHS", 558, 60 } }

local page, box, off, empty
local values, rows = {}, {}

local function text(parent, font, x, y, width, justify)
  local fs = parent:CreateFontString(nil, "ARTWORK", font)
  fs:SetPoint("TOPLEFT", parent, "TOPLEFT", x, y)
  fs:SetWidth(width)
  fs:SetJustifyH(justify or "LEFT")
  return fs
end

local function show(v, suffix)
  if v == nil then return "-" end
  return tostring(v) .. (suffix or "")
end

function Tab.Refresh()
  if not page then return end
  local s = R2F.AlteracValley.Stats()
  local on = R2F.Gameplay.IsOn("avcount") and true or false
  if box.SetChecked then box:SetChecked(on) end
  off:SetShown(not on)
  values.MATCHES:SetText(show(s.total))
  values.WINS:SetText(show(s.wins))
  values.LOSSES:SetText(show(s.losses))
  values.RATE:SetText(show(s.rate, "%"))
  values.GAINED:SetText(show(s.gained))
  values.WINAVG:SetText(show(s.winAvg))
  values.LOSSAVG:SetText(show(s.lossAvg))
  values.REP:SetText(show(s.rep))
  values.LEFT:SetText(show(s.left))
  values.MATCHESLEFT:SetText(show(s.matchesLeft))
  empty:SetShown(#s.log == 0)
  for i = 1, ROWS do
    local m, row = s.log[i], rows[i]
    row.WHEN:SetText(m and date and date("%d %b %H:%M", m.when) or "")
    row.RESULT:SetText(m and (m.won and L.PVP_WON or L.PVP_LOST) or "")
    if m then R2F.Theme.PaintText(row.RESULT, m.won and "good" or "bad") end
    row.REP:SetText(m and show(m.rep) or "")
    row.TIME:SetText(m and (m.secs and L.PVP_MINUTES:format(math.floor(m.secs / 60 + 0.5)) or "-") or "")
    row.KB:SetText(m and show(m.kills) or "")
    row.HK:SetText(m and show(m.hks) or "")
    row.DEATHS:SetText(m and show(m.deaths) or "")
  end
end

function Tab.Build(f)
  if page then return end
  page = f
  local head = text(f, "R2FHeading", 12, -10, 300)
  head:SetText(L.PVP_HEAD)
  box = UI.CheckButton(f, L.PVP_COUNT)
  box:SetPoint("TOPLEFT", f, "TOPLEFT", 12, -34)
  box:SetScript("OnClick", function()
    R2F.Gameplay.SetOn("avcount", not R2F.Gameplay.IsOn("avcount"))
    Tab.Refresh()
  end)
  off = text(f, "R2FDim", 12, -60, W)
  off:SetText(L.PVP_OFF)

  for col, keys in ipairs({ LEFT, RIGHT }) do
    local x = col == 1 and 12 or 332
    for i, key in ipairs(keys) do
      local y = -84 - (i - 1) * 22
      text(f, "R2FBody", x, y, 190):SetText(L["PVP_" .. key])
      values[key] = text(f, "R2FHeading", x + 194, y, 90, "RIGHT")
    end
  end

  text(f, "R2FHeadingSmall", 12, -208, 300):SetText(L.PVP_RECENT)
  for _, c in ipairs(COLS) do
    text(f, "R2FDimSmall", 12 + c[2], -232, c[3]):SetText(L["PVP_COL_" .. c[1]])
  end
  for i = 1, ROWS do
    rows[i] = {}
    for _, c in ipairs(COLS) do
      rows[i][c[1]] = text(f, "R2FBody", 12 + c[2], -252 - (i - 1) * ROW_H, c[3])
    end
  end
  empty = text(f, "R2FDim", 12, -252, W)
  empty:SetText(L.PVP_NONE)
end
