# Blueprint Snapshot Index -- Shadow of Mana

Ce fichier liste tous les Blueprints documentes avec leur date de dernier snapshot.
Un snapshot perime (> 1 jalon sans mise a jour) = fiche a regenerer depuis le graphe reel (MCP UE5.9) avant modification.

---

## Regle de lecture

Avant tout travail sur un BP, Claude lit le fichier snapshot correspondant.
Si absent ou marque PERIME : regenerer la fiche depuis le graphe reel (MCP UE5.9, editeur ouvert) avant de continuer.

---

## Blueprints documentes

| Blueprint | Fichier | Dernier snapshot | Jalon | Statut |
|---|---|---|---|---|
| BP_SoM_HeroCharacter | [BP_SoM_HeroCharacter.md](BP_SoM_HeroCharacter.md) | 02/01/2027 | Audit global ; ART-Hero ; ENEMY-Boss1 (WorldState, arme de depart) ; UI-RadialRefacto (bRadialUnlocked supprime) ; QA-DettesC1 (attaques, roulade) ; HUD-LockOutline (camera : MI_PP_LockHalo) ; UI-InteractPrompt ; ANIM-Pass1-Tech ; FORGE-Draft ; SYS-TalentTree ; MAP-Mantis ; ANIM-Pass1-Hero etape A + B (Move) | PERIME -- regenerer depuis le graphe |
| BP_SoM_PlayerController | [BP_SoM_PlayerController.md](BP_SoM_PlayerController.md) | 23/12/2026 | UI-RadialRefacto2 (ValidateRadial, Cancel, ChangeCat, quickslots) ; COMBAT-LockOnRefacto ; HUD-LockOnTarget (UpdateLockOnUIIndicator) ; UI-RadialRefacto (OpenRadial, raccourcis) ; SYS-LoadGame (OnHeroDied -> ApplyLoadedSave) ; QA-DettesC1 (Tick : point de lock pendant l'esquive) ; HUD-LockOutline (halo, point masque) ; UI-GameMenu (GameMenuRef, Open / Close / ToggleGameMenu, IA_UI_*) ; SYS-EssenceDrop (OnHeroDied : SetEssenceDrop + RespawnPendingEssenceDrop ; RespawnAtLastFountain) ; UI-InteractPrompt ; ANIM-Pass1-Tech | A JOUR |
| BP_SoM_GameMode | [BP_SoM_GameMode.md](BP_SoM_GameMode.md) | 31/12/2026 | SYS-LoadGame (HasSave, LoadGame, DeleteSave, ApplyLoadedSave, OnGameLoaded) ; MAP-C1Level (OnWorldReset, ActivateFountain, CollectFountainTransform par ID) ; SYS-FixSaveFontaines (ActivateFountain -> MarkFountainActivated) ; SYS-EssenceDrop (GetEssenceDropSpot, RespawnPendingEssenceDrop ; heros releve de la demi-capsule au respawn) ; SYS-LevelUp / FountainTravel / ZoneLevel ; MAP-Mantis ; MAP-Mines (GetEssenceDropSpot apres chute) | A JOUR |
| BP_SoM_GameInstance (+ E_SoM_LaunchIntent, BP_SoM_GameMode_Menu) | [BP_SoM_GameInstance.md](BP_SoM_GameInstance.md) | 16/12/2026 | SYS-LoadGame (crees) | A JOUR |
| UI_MainMenu + UI_ConfirmDialog | [UI_MainMenu.md](UI_MainMenu.md) | 16/12/2026 | SYS-LoadGame (crees) | A JOUR |
| BP_AttributeSet_Base | [BP_AttributeSet_Base.md](BP_AttributeSet_Base.md) | 22/12/2026 | QA-NettoyagePreBoss1 ; ENEMY-Boss1 (SetStatBounds) ; SYS-LevelUp / FountainTravel / ZoneLevel | A JOUR |
| BP_ComboManagerComponent | [BP_ComboManagerComponent.md](BP_ComboManagerComponent.md) | 02/01/2027 | COMBAT-InputBuffer ; COMBAT-PerfectHit ; SYS-LoadGame (LoadData -> HC.EquipWeapon) ; QA-DettesC1 (CanAttack supprime) ; FORGE-Draft ; SYS-TalentTree ; COMBAT-HitFeel 1d ; coup parfait 28/12 ; ANIM-Pass1-Hero etape A | A JOUR |
| BP_BlockComponent | [BP_BlockComponent.md](BP_BlockComponent.md) | 22/12/2026 | COMBAT-Block ; SYS-LevelUp / FountainTravel / ZoneLevel | A JOUR |
| BP_HitFeedbackComponent | [BP_HitFeedbackComponent.md](BP_HitFeedbackComponent.md) | 27/12/2026 | COMBAT-HitFeel | A JOUR |
| BPFL_CombatFX | [BPFL_CombatFX.md](BPFL_CombatFX.md) | 27/12/2026 | COMBAT-HitFeel | A JOUR |
| BP_AttackFxComponent | [BP_AttackFxComponent.md](BP_AttackFxComponent.md) | 02/01/2027 | COMBAT-HitFeel 1d ; ANIM-Pass1-Hero etape A | A JOUR |
| BP_HookTargetComponent | [BP_HookTargetComponent.md](BP_HookTargetComponent.md) | 28/12/2026 | COMBAT-HitFeel 1d | A JOUR |
| BP_ProgressionComponent | [BP_ProgressionComponent.md](BP_ProgressionComponent.md) | 27/12/2026 | SYS-LevelUp (cree) ; plafond 25 ; texte des gains jusqu'a 25 | A JOUR |
| BP_CombatLockOnComponent | [BP_CombatLockOnComponent.md](BP_CombatLockOnComponent.md) | 15/12/2026 | ENEMY-Base | A JOUR |
| BP_MagicComponent | [BP_MagicComponent.md](BP_MagicComponent.md) | 27/12/2026 | Audit global ; UI-RadialRefacto (Quickslots) ; UI-RadialRefacto2 (Quickslots supprimes) ; SYS-FixSaveMagie ; SYS-LoadGame (LoadData remplace) ; COMBAT-HitFeel | A JOUR |
| BP_InventoryComponent | [BP_InventoryComponent.md](BP_InventoryComponent.md) | 19/12/2026 | Audit global ; SYS-LoadGame (LoadData remplace) ; SYS-FixSaveFontaines (Sword_01 au BeginPlay) ; SYS-Items (objets, stock, AddItem) | A JOUR |
| BP_ItemDrop (+ UI_ItemRow, UI_Pg_Items) | [BP_ItemDrop.md](BP_ItemDrop.md) | 23/12/2026 | UI-QuickslotAssign ; UI-InteractPrompt | A JOUR |
| BP_CorruptionComponent | [BP_CorruptionComponent.md](BP_CorruptionComponent.md) | 30/12/2026 | Audit global ; lot 2 Corruption (eveil, dash d'ombre) | A JOUR |
| BP_EssenceDrop | [BP_EssenceDrop.md](BP_EssenceDrop.md) | 21/12/2026 | ENEMY-DropSystem ; SYS-EssenceDrop (reflet du WorldState, ClearEssenceDrop + AutoSave a la recuperation) | A JOUR |
| BP_EssenceOrb | [BP_EssenceOrb.md](BP_EssenceOrb.md) | 06/06/2026 | ENEMY-DropSystem | A JOUR |
| BP_WeaponPickup | [BP_WeaponPickup.md](BP_WeaponPickup.md) | 24/12/2026 | COMBAT-Hache1H ; UI-RadialRefacto (UnlockFeature) ; SYS-LoadGame (OnGameLoaded) ; UI-InteractPrompt ; MAP-Mantis | A JOUR |
| UI_TutorialMessage | [UI_TutorialMessage.md](UI_TutorialMessage.md) | 16/12/2026 | COMBAT-Hache1H ; UI-RadialRefacto (temps reel) | A JOUR |
| BP_SaveGame_SoM | [BP_SaveGame_SoM.md](BP_SaveGame_SoM.md) | 22/12/2026 | UI-RadialRefacto2 (QuickUseSlots) ; UI-FountainMenu ; ENEMY-Boss1 (DefeatedBossIDs) ; UI-RadialRefacto (UnlockedFeatures) ; SYS-FixSaveMagie ; SYS-Items (CarriedItems, StoredItems) ; SYS-EssenceDrop (DroppedEssenceMap) ; SYS-LevelUp / FountainTravel / ZoneLevel | A JOUR |
| BP_Fountain_Actor | [BP_Fountain_Actor.md](BP_Fountain_Actor.md) | 28/12/2026 | UI-FountainMenu ; MAP-C1Level (RequiredBossID) ; ART-Fontaines (22/12/2026) ; UI-InteractPrompt ; ART-V2 ; MAP-Mantis ; recit lot 3 | A JOUR |
| BP_FountainComponent | [BP_FountainComponent.md](BP_FountainComponent.md) | 28/12/2026 | UI-FountainMenu ; MAP-C1Level (ActivateFountain, FountainID par instance) ; SYS-FixSaveFontaines (RefreshFromWorldState, BPI_Saveable retire) ; ART-Fontaines ; recit lot 3 | A JOUR |
| BP_Enemy_Base | [BP_Enemy_Base.md](BP_Enemy_Base.md) | 28/12/2026 | ENEMY-Base ; HUD-LockOnTarget ; ENEMY-Boss1 ; Fix materiau ; MAP-C1Level (montages, DoContactHit, debug retire) ; HUD-LockOutline (GetLockMeshes) ; SYS-Items (DropID, RollDrops) ; COMBAT-HitFeel ; COMBAT-HitFeel 1d | A JOUR |
| BP_Enemy_Lapyn (+ ABP_Lapyn, AM_Lapyn_*, DT_Prog_Lapyn, AN_EnemyContactHit) | [BP_Enemy_Lapyn.md](BP_Enemy_Lapyn.md) | 16/12/2026 | MAP-C1Level (cree) | A JOUR |
| BP_Enemy_Sporgnon (+ ABP_Sporgnon, AM_Sporgnon_*, DT_Prog_Sporgnon) | [BP_Enemy_Sporgnon.md](BP_Enemy_Sporgnon.md) | 22/12/2026 | ART-Mobs (cree) ; ENEMY-Types (patterns, spores) | A JOUR |
| BP_Enemy_Dardelle (+ ABP_Dardelle, AM_Dardelle_*, DT_Prog_Dardelle) | [BP_Enemy_Dardelle.md](BP_Enemy_Dardelle.md) | 17/12/2026 | ART-Mobs (cree) ; ENEMY-Types (vol, patterns, dard tire) | A JOUR |
| BP_Enemy_GrandLapyn (+ AM_GrandLapyn_*, DT_Prog_GrandLapyn) | [BP_Enemy_GrandLapyn.md](BP_Enemy_GrandLapyn.md) | 24/12/2026 | ENEMY-MiniBoss (cree) | A JOUR |
| BP_Enemy_Loup / Blob / Taupe + BP_AttackMoveComponent | [BP_Enemy_Mountain.md](BP_Enemy_Mountain.md) | 25/12/2026 | ENEMY-Mountain (cree) | A JOUR |
| BP_FlyingComponent | [BP_FlyingComponent.md](BP_FlyingComponent.md) | 17/12/2026 | ENEMY-Types (cree) | A JOUR |
| BP_SporeCloud + BP_EnemyProjectile_Homing | [Enemy_Attacks.md](Enemy_Attacks.md) | 17/12/2026 (+19/12/2026 tag Unblockable) | ENEMY-Types (crees) ; COMBAT-Block | A JOUR |
| BP_EnemySpawnPoint | [BP_EnemySpawnPoint.md](BP_EnemySpawnPoint.md) | 16/12/2026 | MAP-C1Level (cree) | A JOUR |
| BP_Enemy_Boss_Base | [BP_Enemy_Boss_Base.md](BP_Enemy_Boss_Base.md) | 17/12/2026 | ENEMY-Boss1 (cree) ; SYS-LoadGame (OnGameLoaded) ; MAP-C1Level (DeathMontage remonte) ; ENEMY-Types (SetAttackTurning deplace dans le composant) | A JOUR |
| BP_Enemy_Boss1 (+ BP_Boss1_Shard) | [BP_Enemy_Boss1.md](BP_Enemy_Boss1.md) | 17/12/2026 | ENEMY-Boss1 (cree) ; QA-DettesC1 (Fauche 3.2, Eclats hauteur + tete chercheuse) | A JOUR |
| BP_Boss_* (Acte 1) + BP_GroundAOE | [BP_Boss_Acte1.md](BP_Boss_Acte1.md) | 27/12/2026 | ENEMY-Acte1 (crees) ; niveaux Fauve / Artificier | A JOUR |
| BP_EnemyPatternComponent (ex-BP_BossPatternComponent ; + BTTask_RunEnemyPattern, BT_Boss1, BT_Enemy_Patterns, AN_EnemyEvent, BPI_EnemyEvents, S_EnemyPattern) | [BP_EnemyPatternComponent.md](BP_EnemyPatternComponent.md) | 17/12/2026 | ENEMY-Boss1 (cree) ; QA-DettesC1 (boucle SelectPattern) ; ENEMY-Types (renomme, generalise aux mobs, SetAttackTurning) | A JOUR |
| BP_BossArenaTrigger + UI_BossBar | [BP_BossArenaTrigger.md](BP_BossArenaTrigger.md) | 16/12/2026 | ENEMY-Boss1 (crees) | A JOUR |
| BP_WorldStateComponent | [BP_WorldStateComponent.md](BP_WorldStateComponent.md) | 21/12/2026 | ENEMY-Boss1 (cree) ; UI-RadialRefacto (UnlockFeature) ; MAP-C1Level (OnBossDefeated) ; SYS-FixSaveFontaines (ActivatedFountainIDs) ; SYS-Shortcuts (OpenedShortcutIDs) ; SYS-EssenceDrop (PendingEssence*, SetEssenceDrop, ClearEssenceDrop) | A JOUR |
| BP_Shortcut_Base + BP_Shortcut_Door + BP_Shortcut_Ladder + BP_Shortcut_Rockfall + BP_Shortcut_Lift | [BP_Shortcut.md](BP_Shortcut.md) | 29/12/2026 | SYS-ShortcutRockfall ; MAP-Mantis ; SYS-ShortcutLift ; nacelle R3 (LiftOff) ; cages | A JOUR |
| BP_FallDamageComponent | [BP_FallDamageComponent.md](BP_FallDamageComponent.md) | 31/12/2026 | Degats de chute (cree) ; MAP-Mines (dernier sol pour l'Essence, sol AmortiChute) | A JOUR |
| BP_JewelPassage | [BP_JewelPassage.md](BP_JewelPassage.md) | 31/12/2026 | MAP-Mines (cree) | A JOUR |
| BP_Boss_Jewel (+ BP_JewelRock) | [BP_Boss_Jewel.md](BP_Boss_Jewel.md) | 31/12/2026 | ENEMY-Jewel (cree) | A JOUR |
| BP_StoryTrigger | [BP_StoryTrigger.md](BP_StoryTrigger.md) | 01/01/2027 | NAR-Colosse | A JOUR |
| BP_CollapseFloor | [BP_CollapseFloor.md](BP_CollapseFloor.md) | 28/12/2026 | MAP-Mantis (cree) | A JOUR |
| BP_NPC_Pretresse | [BP_NPC_Pretresse.md](BP_NPC_Pretresse.md) | 28/12/2026 | ENEMY-Boss1 (cree) | A JOUR |
| BP_EnemyStatsComponent | [BP_EnemyStatsComponent.md](BP_EnemyStatsComponent.md) | 26/12/2026 | ENEMY-Base (cree) ; ENEMY-Acte1 | A JOUR |
| BP_Enemy_Knight | [BP_Enemy_Knight.md](BP_Enemy_Knight.md) | 05/06/2026 (+15/12/2026 partiel) | QA-NettoyagePreBoss1 | A JOUR |
| BP_AIController_Enemy_Base | [BP_AIController_Enemy_Base.md](BP_AIController_Enemy_Base.md) | 16/12/2026 | ENEMY-Boss1 (BT du pion) | A JOUR |
| BP_Weapon_Base | [BP_Weapon_Base.md](BP_Weapon_Base.md) | 28/12/2026 | COMBAT-Hache1H ; SYS-WeaponXP (GrantWeaponXP a l'overlap) ; SYS-WeaponData ; FORGE-Draft ; SYS-TalentTree ; COMBAT-HitFeel 1d | A JOUR |
| BP_Spell_Base | [BP_Spell_Base.md](BP_Spell_Base.md) | 05/06/2026 | Audit global | A JOUR |
| BP_Spell_Heal | [BP_Spell_Heal.md](BP_Spell_Heal.md) | 05/06/2026 | Audit global | A JOUR |
| BP_Spell_Attack | [BP_Spell_Attack.md](BP_Spell_Attack.md) | 05/06/2026 | Audit global | A JOUR |
| BP_Spell_Buff | [BP_Spell_Buff.md](BP_Spell_Buff.md) | 05/06/2026 | Audit global | A JOUR |
| BP_Spell_Debuff | [BP_Spell_Debuff.md](BP_Spell_Debuff.md) | 05/06/2026 | Audit global | A JOUR |
| UI_HUD_Main | [UI_HUD_Main.md](UI_HUD_Main.md) | 28/12/2026 (ajouts) | HUD-LockOnTarget / HUD-Quickslots ; remanence d'endurance | A JOUR |
| UI_TargetFrame | [UI_TargetFrame.md](UI_TargetFrame.md) | 15/12/2026 | HUD-LockOnTarget (cree) | A JOUR |
| UI_PerfectHitCue | [UI_PerfectHitCue.md](UI_PerfectHitCue.md) | 15/12/2026 | COMBAT-PerfectHit (cree) | A JOUR |
| UI_QuickslotIcon | [UI_QuickslotIcon.md](UI_QuickslotIcon.md) | 24/12/2026 | HUD-Quickslots (cree) ; UI-RadialRefacto (lit MagicComponent) ; UI-RadialRefacto2 (lit QuickUseComponent) ; SYS-Consumables (icones d'objets) ; SYS-Consumables finitions | A JOUR |
| UI_Radial_Main | [UI_Radial_Main.md](UI_Radial_Main.md) | 23/12/2026 | UI-RadialRefacto ; UI-RadialRefacto2 (CurrentTab, PopulateItemSlots, sorts complets) ; FORGE-Draft | A JOUR |
| BP_WeaponProgressComponent | [BP_WeaponProgressComponent.md](BP_WeaponProgressComponent.md) | 23/12/2026 | SYS-WeaponXP (cree ; FlushSave) ; FORGE-Draft | A JOUR |
| BP_Forge_Actor / UI_Forge / UI_ForgeRow | [UI_Forge.md](UI_Forge.md) | 28/12/2026 | FORGE-Draft (cree) ; recit lot 3 | A JOUR |
| BP_Fee | [BP_Fee.md](BP_Fee.md) | 28/12/2026 | recit lot 3 (cree) | A JOUR |
| BP_CinePurification | [BP_CinePurification.md](BP_CinePurification.md) | 30/12/2026 | recit lot 3 (cree) | A JOUR |
| BP_TalentComponent / UI_WeaponTree / UI_TalentNode | [BP_TalentComponent.md](BP_TalentComponent.md) | 23/12/2026 | SYS-TalentTree (cree) | A JOUR |
| BP_QuickUseComponent | [BP_QuickUseComponent.md](BP_QuickUseComponent.md) | 27/12/2026 | UI-QuickslotAssign ; SYS-Consumables (UseItem reel, IsBusy) ; SYS-Consumables finitions ; COMBAT-HitFeel | A JOUR |
| UI_FountainMenu | [UI_FountainMenu.md](UI_FountainMenu.md) | 22/12/2026 | UI-FountainMenu ; MAP-C1Level (FountainID passe a la creation) ; SYS-LevelUp / FountainTravel / ZoneLevel | A JOUR |
| UI_GameMenu (+ Tab, pages) | [UI_GameMenu.md](UI_GameMenu.md) | 24/12/2026 | UI-QuickslotAssign ; SYS-WeaponXP (bouton de rechargement) ; nom d'arme | A JOUR |
| UI_Pg_Shortcuts (+ QuickslotRow, SpellRow, QuickslotPicker) | [UI_Shortcuts.md](UI_Shortcuts.md) | 19/12/2026 | UI-QuickslotAssign (cree) | A JOUR |

---

## Interfaces documentees

| Asset | Fichier | Dernier snapshot | Jalon | Statut |
|---|---|---|---|---|
| BPI_Lockable | [BPI_Lockable.md](BPI_Lockable.md) | 17/12/2026 | HUD-LockOnTarget (GetTargetInfo, GetLockDotLocation) ; HUD-LockOutline (GetLockMeshes, convention de stencil) | A JOUR |
| BPI_Interactable + BP_InteractionComponent | [BP_InteractionComponent.md](BP_InteractionComponent.md) | 23/12/2026 | UI-InteractPrompt (cree) | A JOUR |
| BPI_Saveable | *(snapshot a creer)* | -- | SYS-SaveGame | MANQUANT |

---

## Blueprints non documentes (peripheriques / tests)

| Blueprint | Raison |
|---|---|
| BP_Enemy_Sword01 | Arme physique ennemie -- pas de variables, overlap -> BPI_TakeDamage avec degats = stat Attaque du porteur (EnemyStats) |
| BP_Weapon_Sword / BP_Weapon_2HSword / BP_Weapon_Axe | Sous-classes BP_Weapon_Base, variable unique RowName (Axe : visuel WeaponStaticMesh) |
| BP_SpellCategoryThresholds | Objet data seul, TMap<E_SpellCategory,int32> |
| ANS_PerfectWindow | Notify state : Begin/End -> ComboManager.Open/ClosePerfectWindow (GetComponentByClass) |
| AN_ComboWindow | Notify : GetComponentByClass(ComboManager) sur le porteur -> OnComboWindow |
| BTTask_PerformAttack / BTService_CheckAggroDistance | BT Tasks -- documenter a ENEMY-Types C2 |
| BP_enemyTest / BP_Enemy_TestBed | Assets de test -- hors scope doc |
| BP_Debug_Fountain / BP_Debug_UnlockDeity | Assets debug -- hors scope doc |
| BP_WobbleTarget / BP_JumpPad / BP_DoorFrame | Prototypage niveau -- hors scope doc |
| CS_EnemyDeath / CS_HitReceived | CameraShake -- pas de variables exposees |
| ABP_Hero / ABP_Unarmed | AnimBlueprint -- audit visuel UE5 requis |
| CR_Mannequin_* | ControlRig -- hors scope doc |

---

## DataTables documentees

| DataTable | Fichier | Dernier snapshot | Statut |
|---|---|---|---|
| DT_StatList | [DT_StatList.md](DT_StatList.md) | 04/06/2026 | A JOUR (structure partielle) |
| DT_Prog_EnemyBase | [DT_Prog_EnemyBase.md](../DataTables/DT_Prog_EnemyBase.md) | 15/12/2026 | A JOUR |
| DT_Weapons | *(a creer)* | -- | MANQUANT |
| DT_Combo_Sword | *(a creer)* | -- | MANQUANT |
| DT_Deities | *(a creer)* | -- | MANQUANT |
| DT_Spells | *(a creer)* | -- | MANQUANT |

---

## Structs / Enums documentes

| Asset | Fichier | Dernier snapshot | Statut |
|---|---|---|---|
| StatStruct | [StatStruct.md](../Structs/StatStruct.md) | 04/06/2026 | A JOUR |
| EStatType | [EStatType.md](../Structs/EStatType.md) | 04/06/2026 | PARTIEL |
| EElementType | [EElementType.md](../Structs/EElementType.md) | 04/06/2026 | PARTIEL |
| S_EnemyStatsRow | [S_EnemyStatsRow.md](../Structs/S_EnemyStatsRow.md) | 15/12/2026 | A JOUR |

---

## Anomalies detectees -- audit 05/06/2026

| # | BP | Anomalie | Severite | Jalon cible |
|---|---|---|---|---|
| 1 | BP_SoM_HeroCharacter | ~~`bRadialUnlocked` a un espace trailing dans le nom~~ RESOLU 16/12/2026 (COMBAT-Hache1H) | -- | -- |
| 2 | BP_AttributeSet_Base | `StaminaCurrent` encore en variable native en plus de StatValues | Faible | SYS-Cleanup C2 |
| 3 | BP_AttributeSet_Base | `EssenceValue` et `Corruption` dupliques : native ET StatValues | Faible | SYS-Cleanup C2 |
| 4 | BP_Enemy_Base | `WeaponClass` hardcode en BP_Enemy_Sword01_C* | CLOS 15/12/2026 : les ennemis ne changent pas d'arme, chaque type regle sa WeaponClass | -- |
| 5 | BP_Enemy_Base | `TriggerHitFlash` present malgre Hit Flash ABANDONNE | Faible | Nettoyage C2 |
| 6 | BP_Enemy_Knight | `EnableWeaponCollision_0` et `EnableWeaponCollision` coexistent | CLOS 15/12/2026 : doublons fusionnes | -- |
| 7 | BP_SaveGame_SoM | Variable `CurrentSaveGame` auto-referentielle dans le SaveGame | A verifier | Avant prochain SYS-Save |
| 8 | UI_HUD_Main | `PlayerCharacterRef` de type vide (vestige debug) | Faible | UI-HUDPolish C4 |
| 9 | BP_SaveGame_SoM | ~~`SpellUsageCounters` type FName~~ CLOS 16/12/2026 (SYS-FixSaveMagie) : bien une Map Name->Integer, ecrite/lue par BP_MagicComponent | -- | -- |
| 10 | BP_Fountain_Actor | ~~Event Tick : dead code~~ CLOS 22/12/2026 (le Tick pilote la transition) | -- | -- |
| 11 | BP_SoM_PlayerController | InitializeSystems contient DebugPrintVar (macro debug) | CLOS 15/12/2026 : retire | -- |

| BP_StatusEffectComponent | [BP_StatusEffectComponent.md](BP_StatusEffectComponent.md) | 20/12/2026 | SYS-StatusEffects (cree, branche heros + ennemis) | A JOUR |

---

*Derniere mise a jour : 20/12/2026 -- SYS-StatusEffects*
| UI_WeaponRow | [UI_WeaponRow.md](UI_WeaponRow.md) | 23/12/2026 | SYS-WeaponXP ; FORGE-Draft ; SYS-TalentTree | A JOUR |
