# BP_SoM_GameInstance (+ E_SoM_LaunchIntent, BP_SoM_GameMode_Menu) -- Snapshot

**Path UE5 :** `/Game/Core/BP_SoM_GameInstance` (GameInstance du projet, DefaultEngine.ini GameInstanceClass)
**Parent :** GameInstance
**Dernier snapshot :** 16/12/2026 -- SYS-LoadGame (cree)

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| LaunchIntent | E_SoM_LaunchIntent | None / NewGame / Continue (noms internes NewEnumerator0/1/2) -- choix du menu, lu et remis a None par BP_SoM_GameMode.ReceiveBeginPlay |
| GameplayMap | Name | Niveau ouvert par le menu : L_Boss1Test (passera au niveau C1 avec MAP-C1Level) |

## Intentions et gotchas

- Ne transporte que l'intention de lancement d'un niveau a l'autre, aucune donnee de jeu (source unique de la save = GameMode.CurrentSaveGame).

## BP_SoM_GameMode_Menu

- `/Game/Core/BP_SoM_GameMode_Menu`, enfant de BP_SoM_GameMode ; GameMode de L_MainMenu (World Settings)
- DefaultPawnClass = None, PlayerControllerClass = PlayerController (moteur) -- exception voulue a la regle "PC = BP_SoM_PlayerController" (pas de heros a l'ecran titre)
- ReceiveBeginPlay (sans appel parent) : CreateWidget UI_MainMenu, AddToViewport, SetInputMode_UIOnlyEx, curseur visible
- Herite HasSave / DeleteSave du GameMode (points d'entree uniques)

## Dependances

**Lu par :** BP_SoM_GameMode (ReceiveBeginPlay), UI_MainMenu (OpenGameplay)
