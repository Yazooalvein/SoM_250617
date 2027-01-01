# BP_Forge_Actor / UI_Forge / UI_ForgeRow -- Snapshot (23/12/2026, FORGE-Draft)

**Paths :** /Game/Systems/Forge/BP_Forge_Actor ; /Game/UI/Widgets/Forge/UI_Forge, UI_ForgeRow
**Role :** ecran de forge provisoire (placeholder du PNJ forgeron).

- BP_Forge_Actor (copie de BP_WeaponPickup : PickupRange, PickupMesh = brasero V2) : GetInteractPrompt "Forger" ; Interact -> UI_Forge, curseur, UIOnly, IMC_Menu
- UI_Forge : Refresh = une ligne par arme decouverte (niveau, cout, materiaux portes / requis, raison du refus) ; Btn_Back rend IMC_Gameplay
- UI_ForgeRow : WeaponID ; clic -> UpgradeWeapon puis UI_Forge.Refresh

**Donnees :** DT_ForgeRecipes (FSoM_ForgeRecipe : RequiredBossID, EssenceCost, MaterialIDs, MaterialQty, DamageMult, VisualMesh)
**Dettes :** UI a refaire (art), manette non testee.

**SYS-TalentTree (23/12)** : aucun talent ici, la forge ne fait que forger.

## MAJ 28/12/2026 -- BP_NPC_Forgeron (/Game/Systems/Story)
- Enfant de BP_Forge_Actor (Interact herite) ; invite "Parler au forgeron" ; composants Nain (SK_Nain), Corps (capsule) ; brasero masque ; rayon 160
- Tick : UI_Forge present -> A_Nain_Attente, tourne vers le heros ; sinon A_Nain_Forge ; NS_Hit_Block a la fin de chaque boucle
- Variables : bEnDiscussion, PosAnim
- Interact (BP_Forge_Actor) : n'ouvre UI_Forge que s'il n'est pas deja affiche

## MAJ 01/01/2027 -- NAR-Colosse
- BP_NPC_Forgeron : replique a l'ouverture de la forge (avant / apres Boss_Jewel) ; timer MajColosse (1 s) : acteurs tagues ColosseVillage visibles si le Jewel est vaincu
