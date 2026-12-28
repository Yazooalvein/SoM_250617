# BP_FountainComponent -- Snapshot

**Path UE5 :** `/Game/Systems/Save/BP_FountainComponent`
**Parent :** ActorComponent
**Interfaces :** BPI_Interactable (via BP_Fountain_Actor) ; BPI_Saveable RETIRE le 19/12/2026
**Dernier snapshot :** 07/06/2026 -- UI-FountainMenu

---

## Variables

| Nom | Type | Notes |
|---|---|---|
| FountainID | FName | Identifiant unique -- renseigner dans Details panel de chaque instance niveau |
| bIsActivated | bool | false = jamais active, true = deja active au moins une fois |

## Fonctions

| Nom | Inputs | Outputs | Notes |
|---|---|---|---|
| OnPlayerInteract | -- | -- | Point d'entree unique -- appele via BPI_Interactable.Interact sur BP_Fountain_Actor |
| ~~SaveData~~ | -- | -- | SUPPRIME 19/12/2026 : jamais appele (le composant vit sur la fontaine, pas sur le heros) |
| ~~LoadData~~ | -- | -- | SUPPRIME 19/12/2026 : remplace par RefreshFromWorldState |

## Logique OnPlayerInteract

```
Branch(bIsActivated)
  False (1ere activation) :
    SET bIsActivated = true
    GetOwner -> Cast BP_Fountain_Actor -> FountainLight -> SetIntensity(2000) + SetLightColor(chaud)
    GetPlayerController -> Cast PC -> GetGameMode -> Cast GameMode -> OnFountainRest(FountainID)
  True (interactions suivantes) :
    GetPlayerController -> Cast PC
    CreateWidget(UI_FountainMenu, OwningPlayer=PC) -> AddToViewport
    GetSubsystem(EnhancedInputLocalPlayerSubsystem) -> RemoveIMC(IMC_Gameplay) -> AddIMC(IMC_Menu)
    SetShowMouseCursor(true) -> SetInputModeUIOnly
```

## Dependances

**Appelle :** BP_SoM_GameMode.OnFountainRest, BP_Fountain_Actor.FountainLight, UI_FountainMenu
**Appele par :** BP_Fountain_Actor.Interact (via BPI_Interactable)
**Contenu dans :** BP_Fountain_Actor

## Dettes actives

- FountainID hardcode None dans UI_FountainMenu.Se reposer -> passer via variable widget C2
- Se reposer : PurgeCorruption non branche -> corriger avant ENEMY-Base
- Se reposer : respawn ennemis stub -> MAP-C1Level

## Mise a jour 16/12/2026 -- MAP-C1Level

- FountainID : Instance Editable (renseigner sur chaque fontaine posee : Fountain_C1_Depart, Fountain_C1_Boss1)
- OnPlayerInteract : 1re activation -> allume la lumiere + GameMode.**ActivateFountain**(FountainID) (save sans soin ni reapparition) ; ensuite -> CreateWidget UI_FountainMenu avec FountainID (Expose on Spawn)
- Dette resolue : FountainID hardcode None dans UI_FountainMenu

## Mise a jour 19/12/2026 -- SYS-FixSaveFontaines

- **Bug corrige** : LoadData n'etait jamais appele (GetComponentsByInterface ne cherche que sur le heros) -> apres Continue ou mort, une fontaine activee se comportait comme neuve (lumiere eteinte, re-activation au lieu du menu)
- **ReceiveBeginPlay** : bind GameMode.OnGameLoaded -> RefreshFromWorldState, puis appel direct
- **RefreshFromWorldState** (evenement) : WorldState.IsFountainActivated(FountainID) -> bIsActivated = true + LightUp
- **LightUp** (fonction) : PointLight du BP_Fountain_Actor a 2000, couleur chaude (1.0, 0.625, 0) ; utilise aussi par OnPlayerInteract
- Gotcha DSL : dans un composant, `Actor.GetComponentByClass` (pas `self.`)
- Note : BP_Fountain_Actor.ReceiveActorEndOverlap remet la lumiere a 500 bleu meme pour une fontaine activee (comportement d'avant, a revoir -> Dettes)


## Mise a jour 22/12/2026 -- ART-Fontaines
- OnPlayerInteract, 1re activation : bIsActivated, puis BP_Fountain_Actor.**PlayActivation** (au lieu de LightUp), puis GameMode.ActivateFountain
- **LightUp** (rechargement, RefreshFromWorldState) : appelle BP_Fountain_Actor.**ShowSacred** (ne regle plus la lumiere lui-meme)

## MAJ 28/12/2026 (recit lot 3)
- 1re activation : au lieu de PlayActivation direct, SpawnActor BP_Fee (90 cm a droite du heros) puis Purifier(fontaine) ; ActivateFountain inchange, appele tout de suite

- UI_FountainMenu : cree seulement s'il n'est pas deja affiche (Interact se repete tant que la touche est tenue)
