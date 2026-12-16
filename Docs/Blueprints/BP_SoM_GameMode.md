# BP_SoM_GameMode -- Snapshot

**Path UE5 :** `/Game/Core/BP_SoM_GameMode`
**Parent :** GameModeBase
**Dernier snapshot :** 16/12/2026 -- SYS-LoadGame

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
| CollectSaveData | FountainID:FName | Cree une save neuve puis SaveData via BPI_Saveable (GetComponentsByInterface) |
| CollectFountainTransform | FountainID:FName | ⚠️ prend index 0 -- filtrage par FountainID -> C2 |
| WriteSave | -- | SaveGameToSlot(CurrentSaveGame, CurrentSlotName) -- seul appel a SaveGameToSlot du projet |

## Intentions et gotchas

- Soigner et purger AVANT de collecter : la save contient l'etat repose.
- Chargement apres une image : les acteurs du niveau font leur BeginPlay avant celui du GameMode (et les composants du heros s'initialisent) -> la save est appliquee ensuite, et les acteurs dependants de la save se reverifient sur OnGameLoaded.
- BP_SoM_GameMode_Menu (enfant, ecran titre) herite de HasSave / DeleteSave : le menu n'appelle jamais les fonctions de save du moteur directement.

## Dependances

**Appelle :** BP_SaveGame_SoM, BPI_Saveable (GetComponentsByInterface), BP_AttributeSet_Base (SetStatValue), BP_CorruptionComponent (PurgeCorruption), BP_SoM_GameInstance (LaunchIntent)
**Appele par :** BP_FountainComponent.OnPlayerInteract, UI_FountainMenu (Se reposer), BP_SoM_PlayerController.OnHeroDied (ApplyLoadedSave), UI_MainMenu (HasSave, DeleteSave via le GameMode du menu)

## Dettes actives

- `CollectFountainTransform` prend index 0 -> filtrage par FountainID a faire C2
- `CollectSaveData` cree une save neuve a chaque fontaine : ActivatedFountains ne garde que la derniere -> C2
- SET HP/ST/MP de ApplyFountainEffects = doublon avec la restauration de OnHeroDied -> nettoyage C2

## Notes techniques

- PlayerControllerClass = BP_SoM_PlayerController (regle permanente)
- OnFountainRest = UNIQUE point d'entree pour toute save -- ne jamais appeler SaveGameToSlot ailleurs
