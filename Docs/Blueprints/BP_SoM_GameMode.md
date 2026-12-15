# BP_SoM_GameMode -- Snapshot

**Path UE5 :** `/Game/Core/BP_SoM_GameMode`
**Parent :** GameModeBase
**Dernier snapshot :** 15/12/2026 -- ENEMY-Base

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| CurrentSaveGame | BP_SaveGame_SoM_C* | Instance save en cours |
| CurrentSlotName | FString | Nom du slot |

## Fonctions

| Nom | Inputs | Notes |
|---|---|---|
| OnFountainRest | FountainID:FName | Point d'entree unique save/fontaine : ApplyFountainEffects -> CollectSaveData -> CollectFountainTransform -> WriteSave |
| ApplyFountainEffects | -- | SetStatValue HealthCurrent/ManaCurrent/StaminaCurrent = max, puis PurgeCorruption(0) |
| CollectSaveData | FountainID:FName | Collecte donnees via BPI_Saveable (GetComponentsByInterface) |
| CollectFountainTransform | FountainID:FName | ⚠️ prend index 0 -- filtrage par FountainID -> C2 |
| WriteSave | -- | SaveGameToSlot(CurrentSaveGame, CurrentSlotName) -- seul appel a SaveGameToSlot du projet |

## Intentions et gotchas

- Soigner et purger AVANT de collecter : la save contient l'etat repose (Decisions.md 15/12/2026). WriteSaveAndApplyFountainEffects (ancien nom) n'existe plus.

## Dependances

**Appelle :** BP_SaveGame_SoM, BPI_Saveable (GetComponentsByInterface), BP_AttributeSet_Base (SetStatValue), BP_CorruptionComponent (PurgeCorruption)
**Appele par :** BP_FountainComponent.OnPlayerInteract, UI_FountainMenu (Se reposer), BP_SoM_PlayerController.OnHeroDied

## Dettes actives

- `CollectFountainTransform` prend index 0 -> filtrage par FountainID a faire C2
- SET HP/ST/MP de ApplyFountainEffects = doublon avec AttributeSet.LoadData -> nettoyage C2

## Notes techniques

- PlayerControllerClass = BP_SoM_PlayerController (regle permanente)
- OnFountainRest = UNIQUE point d'entree pour toute save -- ne jamais appeler SaveGameToSlot ailleurs
