-- luacheck config for the Road to Forever addon.
-- `globals` = the only globals the addon may WRITE. Anything else written
-- to _G is a warning. `read_globals` = WoW API the addon reads.
std = "lua51"
max_line_length = 130
exclude_files = { "tests/**" }

globals = {
  "R2F",                    -- the addon's one namespace table
  "R2FDB", "R2FCharDB",     -- SavedVariables (the TOC makes them global)
  "SLASH_R2F1", "SLASH_R2FT1", -- slash command registration (/r2f, /r2ft)
  "SlashCmdList",           -- .R2F field
  "UISpecialFrames",        -- Esc-to-close (append only)
  -- Key Bindings menu labels for Bindings.xml (names fixed by Blizzard)
  "BINDING_HEADER_ROADTOFOREVER", "BINDING_NAME_R2F_TOGGLE", "BINDING_NAME_R2F_MACROS",
  "BINDING_NAME_R2F_TALENTS",
}

read_globals = {
  -- Lua extras WoW provides
  "time", "C_ChatInfo",
  -- Gameplay travel / rare finder (flight paths, group rank, raid markers, minimap vignettes)
  "NumTaxiNodes", "TaxiNodeGetType", "TaxiNodeName", "TakeTaxiNode",
  "UnitIsGroupLeader", "UnitIsGroupAssistant", "UnitClassification", "UnitIsPlayer", "UnitIsDead",
  "SetRaidTarget", "GetRaidTargetIndex", "C_VignetteInfo",
  -- Macros
  "GetNumMacros", "GetMacroIndexByName", "GetMacroInfo", "CreateMacro", "EditMacro",
  "DeleteMacro", "PickupMacro", "MAX_ACCOUNT_MACROS", "MAX_CHARACTER_MACROS",
  -- Action bars, spells, items
  "GetActionInfo", "GetActionText", "GetSpellTexture", "GetItemInfo", "C_Spell", "C_Item",
  -- State
  "CanInspect", "NotifyInspect", "ClearInspectPlayer", "GetItemCount", "GetNumSkillLines", "GetSkillLineInfo",
  "CharacterFrame", "C_Minimap",
  "InCombatLockdown", "GetServerTime", "GetComboPoints", "UnitClass", "IsShiftKeyDown", "IsAltKeyDown", "GetCursorPosition",
  -- Frames / UI
  "CreateFrame", "UIParent", "GameTooltip", "UIErrorsFrame", "DEFAULT_CHAT_FRAME",
  "BackdropTemplateMixin", "C_XMLUtil", "C_Timer", "ChatFontNormal", "GameFontHighlight",
  "ChatEdit_InsertLink", "ChatFrame_OpenChat", "DressUpItemLink", "IsControlKeyDown",
  "CLASS_ICON_TCOORDS", "LOCALIZED_CLASS_NAMES_MALE",
  "PlaySound", "SOUNDKIT",
  -- Main window tabs, minimap button, menu
  "PanelTemplates_SetTab", "PanelTemplates_SetNumTabs", "PanelTemplates_TabResize",
  "GameFontNormalSmall", "GameFontHighlightSmall",
  "Minimap", "GetMinimapShape", "MenuUtil", "UnitCharacterPoints",
  -- Talent export (read-only), read through C_Traits; GetTalentInfo only confirms a
  -- Classic address before a Classic write.
  "GetTalentInfo", "C_Traits", "C_SpecializationInfo", "GetSpellInfo",
  -- TOC metadata for the Home footer
  "C_AddOns", "GetAddOnMetadata",
  -- Talent import preview (read-only)
  "GetTalentTabInfo", "GetLocale", "GetBuildInfo",
  "GetInstanceInfo", "GetBattlefieldWinner", "GetBattlefieldScore", "GetNumBattlefieldScores", "C_PvP", "C_Reputation", "GetFactionInfoByID",
  -- Dungeon entrances the game's world map knows (Waypoint.lua), read only
  "C_EncounterJournal", "C_DeathInfo",
  -- Talent learning (the one talent write: LearnTalent), preview-API detection, guided
  -- mode (Blizzard talent window, read only)
  "LearnTalent", "GetTalentPrereqs", "AddPreviewTalentPoints", "LearnPreviewTalents", "GetCVarBool",
  "ToggleTalentFrame", "PanelTemplates_GetSelectedTab",
  -- Quick settings: game settings via CVars. QuickSettings.lua
  -- reads them through _G (falling back to C_CVar), so only C_CVar is named here.
  "C_CVar",
  -- Mr.BiZ: item quality / icon / links, faction for faction-only quest rewards
  "GetItemIcon", "GetItemInfoInstant", "ITEM_QUALITY_COLORS", "UnitFactionGroup", "UnitRace", "IsQuestFlaggedCompleted", "GameFontDisableSmall",
  -- GearScore: worn items (read), the item tooltip post-call hook (modern clients)
  "GetInventoryItemLink", "TooltipDataProcessor",
  -- Recorder: the loot, vendor and quest windows (read only)
  "GetActionBarToggles", "SetActionBarToggles", "PlaceAction", "PickupAction", "GetCursorInfo", "ClearCursor", "GetBindingKey",
  "EditModeManagerFrame", "C_EditMode",
  "GetLootSlotLink", "GetLootSourceInfo", "GetMerchantNumItems", "GetMerchantItemID", "BuyMerchantItem", "C_MerchantFrame", "GetMerchantItemLink", "GetMerchantItemInfo",
  "GetNumQuestRewards", "GetQuestID", "GetTitleText",
  -- What to train next: the class trainer window (read only)
  "GetNumTrainerServices", "GetTrainerServiceInfo", "GetTrainerServiceLevelReq", "GetTrainerServiceIcon", "C_Texture", "UnitAffectingCombat", "UnitCanAttack", "UnitIsUnit", "UnitHealth", "date", "GetTrainerServiceCost",
  "IsTradeskillTrainer",
  -- API namespaces
  "C_Container", "C_GossipInfo", "C_Map", "C_PlayerInfo", "C_QuestLog", "C_SpellBook", "C_TradeSkillUI",
  "Enum",
  -- Functions the addon calls (all guarded or read-only; see the files for why)
  "AcceptQuest", "CanMerchantRepair", "CancelDuel", "CharacterFrameTitleText", "CompleteQuest",
  "CraftOnlyShowMakeable", "ExpandCraftSkillLine", "ExpandTradeSkillSubClass", "GetActiveTitle",
  "GetCraftDisplaySkillLine", "GetCraftInfo", "GetCraftItemLink", "GetCraftNumReagents",
  "GetCraftReagentInfo", "GetCraftReagentItemLink", "GetCraftSkillLine", "GetGossipActiveQuests",
  "GetInventoryItemDurability", "GetXPExhaustion", "UnitXP", "RAID_CLASS_COLORS", "UnitXPMax", "GetInventoryItemID", "GetMoney", "GetNormalizedRealmName", "GetNumActiveQuests", "GetNumAvailableQuests",
  "GetNumCrafts", "GetNumGossipActiveQuests", "GetNumGossipAvailableQuests", "GetNumGroupMembers",
  "GetNumLootItems", "GetNumQuestChoices", "GetNumQuestItems", "GetQuestMoneyToGet", "GetNumSpellTabs", "GetNumTradeSkills", "GetPlayerInfoByGUID",
  "GetQuestItemLink", "GetQuestReward", "GetRealmName", "GetCurrentRegion", "GetRepairAllCost", "GetShapeshiftForm",
  "GetSpellBookItemName", "GetSpellTabInfo", "GetSubZoneText", "GetTime", "GetTradeSkillInfo",
  "GetTradeSkillItemLink", "GetTradeSkillLine", "GetTradeSkillNumReagents", "GetTradeSkillReagentInfo",
  "GetTradeSkillReagentItemLink", "GetUnitName", "IsInGroup", "IsInInstance", "IsInRaid", "IsModifiedClick",
  "IsMouseButtonDown", "IsPlayerSpell", "IsQuestCompletable", "IsSpellKnown", "IsSpellKnownOrOverridesKnown",
  "LootSlot", "QuestGetAutoAccept", "ReloadUI", "RepairAllItems", "SelectActiveQuest",
  "SelectAvailableQuest", "SelectGossipActiveQuest", "SelectGossipAvailableQuest",
  "SetTradeSkillItemNameFilter", "StaticPopup_Hide", "TradeSkillOnlyShowMakeable", "UnitExists",
  "UnitFullName", "UnitGUID", "UnitIsDeadOrGhost", "UnitOnTaxi", "GetRealZoneText", "UnitLevel", "UnitName", "UnitPVPName", "hooksecurefunc",
  "issecretvalue",
  -- Constants
  "NUM_BAG_SLOTS", "NUM_REAGENTBAG_SLOTS",
}
-- Nothing is vendored in libs\, so there is no
-- third-party code to exclude; LibStub is only read through _G in Minimap.lua.

-- Generated and long-text files: long lines are expected there.
files["**/TalentData.lua"] = { ignore = { "631" } }
files["**/Locale.lua"] = { ignore = { "631" } }
files["**/PriceData.lua"] = { ignore = { "631" } }  -- generated by tools/build_bizme_prices.py
