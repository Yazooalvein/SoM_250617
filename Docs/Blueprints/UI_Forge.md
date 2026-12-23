# BP_Forge_Actor / UI_Forge / UI_ForgeRow -- Snapshot (23/12/2026, FORGE-Draft)

**Paths :** /Game/Systems/Forge/BP_Forge_Actor ; /Game/UI/Widgets/Forge/UI_Forge, UI_ForgeRow
**Role :** ecran de forge provisoire (placeholder du PNJ forgeron).

- BP_Forge_Actor (copie de BP_WeaponPickup : PickupRange, PickupMesh = brasero V2) : GetInteractPrompt "Forger" ; Interact -> UI_Forge, curseur, UIOnly, IMC_Menu
- UI_Forge : Refresh = une ligne par arme decouverte (niveau, cout, materiaux portes / requis, raison du refus) ; Btn_Back rend IMC_Gameplay
- UI_ForgeRow : WeaponID ; clic -> UpgradeWeapon puis UI_Forge.Refresh

**Donnees :** DT_ForgeRecipes (FSoM_ForgeRecipe : RequiredBossID, EssenceCost, MaterialIDs, MaterialQty, DamageMult, VisualMesh)
**Dettes :** UI a refaire (art), manette non testee.

**SYS-TalentTree (23/12)** : aucun talent ici, la forge ne fait que forger.
