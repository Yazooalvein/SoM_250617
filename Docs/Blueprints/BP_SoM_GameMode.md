# BP_SoM_GameMode -- Snapshot

**Path UE5 :** `/Game/Core/BP_SoM_GameMode`
**Parent :** GameModeBase
**Dernier snapshot :** 21/12/2026 -- SYS-EssenceDrop

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| CurrentSaveGame | BP_SaveGame_SoM_C* | Save courante (source unique) : ecrite par CollectSaveData, lue par LoadGame |
| CurrentSlotName | FString | "Slot_1" (3 emplacements = plus tard) |

## Dispatcher

| Nom | Notes |
|---|---|
| OnGameLoaded | Envoye par ApplyLoadedSave ; BP_Enemy_Boss_Base et BP_WeaponPickup s'y abonnent pour reverifier leur etat |

## Fonctions / events

| Nom | Inputs | Notes |
|---|---|---|
| ReceiveBeginPlay | -- | GameInstance.LaunchIntent = Continue -> remet None, fondu noir, Delay 0.1 (tous les BeginPlay passes), LoadGame -> ApplyLoadedSave, fondu retour. Sans intention (PIE directe sur une carte) : rien |
| HasSave | -- -> bool | DoesSaveGameExist(CurrentSlotName) -- point d'entree unique |
| LoadGame | -- -> bool | LoadGameFromSlot -> cast -> CurrentSaveGame ; n'applique rien -- point d'entree unique de lecture |
| DeleteSave | -- | DeleteGameInSlot + CurrentSaveGame = null -- point d'entree unique d'effacement |
| ApplyLoadedSave | -- | SEUL chemin de chargement (lancement + mort) : LoadData sur tous les BPI_Saveable du heros, heros a LastFountainTransform (PlayerStart sans save), puis OnGameLoaded |
| OnFountainRest | FountainID:FName | Point d'entree unique save/fontaine : ApplyFountainEffects -> CollectSaveData -> CollectFountainTransform -> WriteSave |
| ApplyFountainEffects | -- | SetStatValue HealthCurrent/ManaCurrent/StaminaCurrent = max, puis PurgeCorruption(0) |
| CollectSaveData | FountainID:FName | Cree une save neuve, LastFountainID, puis SaveData via BPI_Saveable (GetComponentsByInterface) ; ActivatedFountains vient du WorldState (19/12/2026) |
| CollectFountainTransform | FountainID:FName | ⚠️ prend index 0 -- filtrage par FountainID -> C2 |
| SaveWorldState | -- | 20/12/2026 : save "monde" sans soin ni respawn (WorldState.SaveData dans CurrentSaveGame -> WriteSave) ; appelee a l'ouverture d'un raccourci ; rien si pas de save courante |
| WriteSave | -- | SaveGameToSlot(CurrentSaveGame, CurrentSlotName) -- seul appel a SaveGameToSlot du projet |

## Intentions et gotchas

- Soigner et purger AVANT de collecter : la save contient l'etat repose.
- Chargement apres une image : les acteurs du niveau font leur BeginPlay avant celui du GameMode (et les composants du heros s'initialisent) -> la save est appliquee ensuite, et les acteurs dependants de la save se reverifient sur OnGameLoaded.
- BP_SoM_GameMode_Menu (enfant, ecran titre) herite de HasSave / DeleteSave : le menu n'appelle jamais les fonctions de save du moteur directement.

## Dependances

**Appelle :** BP_SaveGame_SoM, BPI_Saveable (GetComponentsByInterface), BP_AttributeSet_Base (SetStatValue), BP_CorruptionComponent (PurgeCorruption), BP_SoM_GameInstance (LaunchIntent)
**Appele par :** BP_FountainComponent.OnPlayerInteract, UI_FountainMenu (Se reposer), BP_SoM_PlayerController.OnHeroDied (RespawnAtLastFountain, RespawnPendingEssenceDrop, GetEssenceDropSpot), BP_EssenceDrop (AutoSave), BP_QuickUseComponent (AutoSave), UI_MainMenu (HasSave, DeleteSave via le GameMode du menu)

## Dettes actives

- SET HP/ST/MP de ApplyFountainEffects = doublon avec la restauration de OnHeroDied -> nettoyage C2
- `CollectSaveData` : `CurrentSlotName = SaveSlotName` de la save neuve ; sans danger tant que la valeur par defaut reste "Slot_1" (fragile si les 3 slots arrivent)

## Notes techniques

- PlayerControllerClass = BP_SoM_PlayerController (regle permanente)
- Ecriture de la save : ActivateFountain (premiere activation), OnFountainRest (repos) ou SaveWorldState (raccourcis ouverts) -- ne jamais appeler SaveGameToSlot ailleurs

## Mise a jour 16/12/2026 -- MAP-C1Level

- Dispatcher **OnWorldReset** : envoye par OnFountainRest (apres ApplyFountainEffects) et ApplyLoadedSave (avant OnGameLoaded) ; ecoute par BP_EnemySpawnPoint
- **ActivateFountain(FountainID)** : CollectSaveData + CollectFountainTransform + WriteSave, SANS soin ni reapparition (premiere activation, BP_FountainComponent)
- **OnFountainRest(FountainID)** : ApplyFountainEffects -> OnWorldReset -> CollectSaveData -> CollectFountainTransform -> WriteSave (repos via UI_FountainMenu)
- **CollectFountainTransform** : premiere fontaine par defaut, puis celle dont le FountainComponent porte FountainID (dette index 0 resolue)

## Mise a jour 19/12/2026 -- SYS-FixSaveFontaines

- **ActivateFountain** : WorldState.MarkFountainActivated(FountainID) -> CollectSaveData -> CollectFountainTransform -> WriteSave (le WorldState ecrit la liste complete des fontaines dans la save)
- **CollectSaveData** : plus d'Array_Add sur ActivatedFountains ; dette "ActivatedFountains ne garde que la derniere" resolue
- OnFountainRest inchange : la fontaine est deja activee quand on se repose

## Mise a jour 19/12/2026 -- SYS-Items
- ApplyFountainEffects : + InventoryComponent.RefillFromStorage (apres la purge de corruption, avant CollectSaveData)

- (20/12/2026, SYS-StatusEffects) ApplyFountainEffects (repos / voyage) et ApplyLoadedSave (mort / chargement) appellent StatusEffects.ClearEffects sur le heros.

## Mise a jour 21/12/2026 -- SYS-EssenceDrop + correctif respawn

- **GetEssenceDropSpot(HeroLocation) -> DropSpot** : line trace vers le bas (50 m, canal Visibility, locale NoIgnore vide) ; sol trouve -> HeroLocation ; sinon LastFountainTransform.location de la save courante ; (31/12) mort par chute ou en pleine chute -> FallDamage.DernierSolSur
- **RespawnPendingEssenceDrop** : detruit tous les BP_EssenceDrop, puis si WorldState.PendingEssenceAmount > 0 ET PendingEssenceMap = nom du niveau courant (GetCurrentLevelName), spawne un BP_EssenceDrop (EssenceValue = montant) a PendingEssenceLocation ; appelee par PC.OnHeroDied et a la fin d'ApplyLoadedSave (apres les LoadData)
- **RespawnAtLastFountain / ApplyLoadedSave** : le heros est pose a LastFountainTransform.location + (0, 0, demi-hauteur de capsule + 5) -- l'origine d'une fontaine est au sol (avant : heros enfonce et immobile apres la mort)
- Dette : CurrentSaveGame vit dans le GameMode, perdu au changement de niveau -> SYS-FountainTravel

## MAJ 22/12/2026 (SYS-LevelUp / FountainTravel / ZoneLevel)
- Variable bMapEntry ; save chargee a chaque entree de carte (BeginPlay, delai 0,1 s)
- CanSpawnAtSavedFountain (fontaine sauvegardee sur la carte courante, SaveGame.LastFountainMap), IsHeroInCombat (un AIController avec HasAggro), TravelToFountain(FountainID) (hors combat, fontaine activee ; = repos), FaceFountain (voyage, mort, chargement)
- CollectSaveData conserve la fontaine precedente ; CollectFountainTransform n'ecrit que la fontaine correspondante

## MAJ 24/12/2026 (MAP-Mantis)
- CreateInitialSave : CreateSaveGameObject -> CurrentSaveGame -> WorldState.UnlockFeature("Radial") -> CollectSaveData("None") -> WriteSave
- BeginPlay (branche sans chargement) : si not HasSave -> CreateInitialSave
- CanSpawnAtSavedFountain : la branche carte "None" exige aussi LastFountainID != "None"
