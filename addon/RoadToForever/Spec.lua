-- Spec.lua: class and spec identity: which tree leads, and its painting, sigil and hue (SpecData.lua, generated
-- from the site's specs.css). The textures are our own (media/codex); colours of the game's classes are only read.

local _, R2F = ...

local Spec = {}
R2F.Spec = Spec

local ART = "Interface\\AddOns\\RoadToForever\\media\\codex\\art\\"
local ATLAS = "Interface\\AddOns\\RoadToForever\\media\\codex\\codex_sigils"
local DIM = 0.7             -- brightness of a painting whose tree does not lead

-- The data of tree t (1..3) of a class id ("priest"), or nil.
function Spec.Info(class, t)
  local list = class and R2F.SpecData[class]
  return list and list[t] or nil
end

-- The tree with the most points in { n1, n2, n3 } (the first of equals); nil while nothing is spent.
function Spec.Dominant(points)
  local best, most = nil, 0
  for t = 1, 3 do
    local n = points[t] or 0
    if n > most then best, most = t, n end
  end
  return best
end

-- Your class and the tree your real talents lead in; tree nil while they can't be read or nothing is spent.
function Spec.Own()
  local class = R2F.Talents.ClassId()
  local trees = class and R2F.Talents.ReadTrees()
  if not trees then return class, nil end
  local points = {}
  for t, list in ipairs(trees) do
    local n = 0
    for _, x in ipairs(list) do n = n + (x.rank or 0) end
    points[t] = n
  end
  return class, Spec.Dominant(points)
end

-- Puts the spec's sigil, in its hue, on one of our textures. False when there is none.
function Spec.Sigil(tex, class, t)
  local info = Spec.Info(class, t)
  if not info then return false end
  local col, row = info.cell % 8, math.floor(info.cell / 8)
  tex:SetTexture(ATLAS)
  tex:SetTexCoord(col / 8, (col + 1) / 8, row / 4, (row + 1) / 4)
  tex:SetVertexColor(info.hue[1], info.hue[2], info.hue[3])
  return true
end

-- Puts the spec's painting on one of our textures, at full brightness when `lead`. Loaded only when shown.
function Spec.Art(tex, class, t, lead)
  local info = Spec.Info(class, t)
  if not info then return false end
  local ok, res = pcall(tex.SetTexture, tex, ART .. info.key)
  if not ok or res == false then return false end
  local v = lead and 1 or DIM
  tex:SetVertexColor(v, v, v)
  return true
end

function Spec.Hue(tex, class, t, alpha)
  local info = Spec.Info(class, t)
  if info then tex:SetColorTexture(info.hue[1], info.hue[2], info.hue[3], alpha or 1) end
  return info ~= nil
end

-- Your class colour (the game's table), or nil.
function Spec.ClassColor()
  local token = UnitClass and select(2, UnitClass("player"))
  local c = token and RAID_CLASS_COLORS and RAID_CLASS_COLORS[token]
  if c then return c.r, c.g, c.b end
end
