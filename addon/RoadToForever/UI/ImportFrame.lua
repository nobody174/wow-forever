-- UI/ImportFrame.lua: paste box + preview + Import/Cancel.
--
-- Importing writes the addon's own saved library and updates real
-- macros that are ours and unedited, through Macros.lua's combat-checked
-- write path. The button is greyed out in combat; if an import
-- still ran in combat, those macro writes would be queued, not skipped.

local _, R2F = ...
local L = R2F.L
local UI = R2F.UI

local ImportFrame = {}
R2F.ImportFrame = ImportFrame

local frame, edit, preview, importBtn, replaceBox
local parsed -- last successful parse of the box's text, or nil

local function playerClass()
  return R2F.playerClass or select(2, UnitClass("player"))
end

-- Replacing the library throws entries away, so the button says so.
local function paintImport()
  R2F.Deco.SetKind(importBtn, replaceBox:GetChecked() and "danger" or "primary")
end

local function refresh()
  paintImport()
  local text = edit:GetText() or ""
  parsed = nil
  if text:match("^%s*$") then
    preview:SetText("")
    importBtn:Disable()
    return
  end
  local result, err = R2F.Import.Parse(text)
  if not result then
    preview:SetTextColor(1, 0.1, 0.1)
    preview:SetText(err)
    importBtn:Disable()
    return
  end
  parsed = result
  local diff = R2F.Import.Diff(result, R2F.Library.db.library, playerClass(),
    { replace = replaceBox:GetChecked() })
  R2F.Theme.PaintText(preview, "body")
  preview:SetText(R2F.Import.PreviewText(diff))
  importBtn:SetEnabled(not R2F.InCombat())
end

local function doImport()
  if not parsed or R2F.InCombat() then return end
  -- Library write + real-macro updates + chat summary (Import.Commit).
  local diff = R2F.Import.Commit(parsed, playerClass(), time(), { replace = replaceBox:GetChecked() })
  frame:Hide()
  -- Jump to the first tab that got a new macro: a Universal / own-class
  -- one if any, else another class's, shown as a preview.
  local first = diff.firstNewOwn or diff.firstNew
  -- An import holding only another class's macros (plus Universal) opens that class's preview, even when
  -- nothing in it is new (a second import of the same Shaman string).
  local own, other = false, nil
  for _, r in ipairs(parsed.records or {}) do
    if r.class == playerClass() then own = true
    elseif r.class ~= "ANY" and not other then other = r end
  end
  if other and not own then first = other end
  R2F.MacroBook.ShowSection(first and first.class, first and first.section)
end

local function build()
  local f = UI.DialogFrame("R2FImport", UIParent)
  -- Tall enough for a preview of two lines that each wrap (the "will be
  -- updated / left as they are" line).
  f:SetSize(460, 380)
  f:SetPoint("CENTER", 0, 40)
  f:SetFrameStrata("DIALOG")
  f:SetToplevel(true)
  f:EnableMouse(true)
  f:SetMovable(true)
  f:RegisterForDrag("LeftButton")
  f:SetScript("OnDragStart", f.StartMoving)
  f:SetScript("OnDragStop", f.StopMovingOrSizing)
  f:Hide()
  if UISpecialFrames then table.insert(UISpecialFrames, "R2FImport") end

  local title = f:CreateFontString(nil, "ARTWORK", "R2FHeading")
  title:SetPoint("TOP", 0, -18)
  title:SetText(L.IMPORT_TITLE)

  local close = UI.CloseButton(f)
  close:SetPoint("TOPRIGHT", -4, -4)

  local scroll
  scroll, edit = UI.MultiLineEdit(f, "R2FImportScroll", 390, 170)
  scroll:SetPoint("TOPLEFT", 26, -46)

  -- Placeholder text, hidden while the box has text.
  local hint = f:CreateFontString(nil, "ARTWORK", "R2FDim")
  hint:SetPoint("TOPLEFT", scroll, "TOPLEFT", 4, -2)
  hint:SetWidth(380)
  hint:SetJustifyH("LEFT")
  hint:SetText(L.IMPORT_PLACEHOLDER)

  preview = f:CreateFontString(nil, "ARTWORK", "R2FBodySmall")
  preview:SetPoint("TOPLEFT", scroll, "BOTTOMLEFT", 0, -10)
  preview:SetWidth(400)
  preview:SetJustifyH("LEFT")

  -- Clean slate. Unchecked on every open; the preview line changes with it.
  replaceBox = UI.CheckButton(f, L.IMPORT_REPLACE)
  replaceBox:SetPoint("BOTTOMLEFT", 26, 46)
  replaceBox:SetScript("OnClick", refresh)

  importBtn = UI.Button(f, "primary")
  importBtn:SetSize(110, 22)
  importBtn:SetPoint("BOTTOMRIGHT", f, "BOTTOM", -6, 18)
  importBtn:SetText(L.BTN_IMPORT)
  importBtn:SetScript("OnClick", doImport)
  importBtn:Disable()

  local cancel = UI.Button(f, "secondary")
  cancel:SetSize(110, 22)
  cancel:SetPoint("BOTTOMLEFT", f, "BOTTOM", 6, 18)
  cancel:SetText(L.BTN_CANCEL)
  cancel:SetScript("OnClick", function() f:Hide() end)

  -- A paste fires OnTextChanged once, but typing fires it per key; parse on
  -- the next frame at most once, so a big paste is decoded a single time.
  -- HookScript (on our own edit box) keeps InputScrollFrameTemplate's own
  -- handler, which scrolls the box to follow the cursor.
  local pending = false
  edit:HookScript("OnTextChanged", function(self)
    hint:SetShown((self:GetText() or "") == "")
    if pending then return end
    if C_Timer and C_Timer.After then
      pending = true
      C_Timer.After(0.05, function() pending = false; if f:IsShown() then refresh() end end)
    else
      refresh()
    end
  end)
  edit:SetScript("OnEscapePressed", function() f:Hide() end)

  f:SetScript("OnShow", function()
    edit:SetText("")
    replaceBox:SetChecked(false)
    paintImport()
    preview:SetText("")
    hint:Show()
    importBtn:Disable()
    edit:SetFocus()
  end)
  return f
end

function ImportFrame.Show()
  frame = frame or build()
  frame:Show()
end

function ImportFrame.Hide()
  if frame then frame:Hide() end
end

-- PLAYER_REGEN_DISABLED / ENABLED.
function ImportFrame.SetCombat(inCombat)
  if not frame or not frame:IsShown() then return end
  if inCombat then importBtn:Disable() else refresh() end
end
