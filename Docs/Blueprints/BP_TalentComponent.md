# BP_TalentComponent / UI_WeaponTree / UI_TalentNode -- Snapshot (23/12/2026, SYS-TalentTree)

**Paths :** /Game/Systems/Talents/BP_TalentComponent ; /Game/UI/Widgets/Talents/UI_WeaponTree, UI_TalentNode
**Variables :** Choices (Map Name -> Name, cle = TalentID), sauvee dans SaveGame.TalentChoices
**Fonctions :** IsChosen, GetPoints(WeaponID) = niveau - 1 - noeuds acquis, ToggleTalent (AutoSave), GetBonus(WeaponID, Stat), GetEquippedBonus(Stat)
**Donnees :** DT_Talents (WeaponID, Level, Label, Stat = Combo / Attack / AttackSpeed / CritChance / CritDamage, Value)
**UI :** UI_Pg_Weapons.OpenTree remplace la liste par l'arbre ; 2 paliers fixes (Box_Tier2, Box_Tier3) ; Retour = Refresh
**Appele par :** ComboManager, BP_Weapon_Base, UI_WeaponRow, UI_WeaponTree
**Dettes :** au-dela du niveau 3, ajouter des paliers ; design et manette.
