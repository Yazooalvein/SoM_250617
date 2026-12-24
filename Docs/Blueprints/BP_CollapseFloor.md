# BP_CollapseFloor -- Snapshot

**Path UE5** : `/Game/Systems/World/BP_CollapseFloor`
**Parent** : Actor ; **Interface** : BPI_Interactable
**Role** : sol qui s'effondre sous la fontaine brisee et envoie le heros dans l'arene (MAP-Mantis).
**Dernier snapshot** : 24/12/2026 -- MAP-Mantis

## Composants
Root, SlabMesh, HoleMesh (masque), FountainProp (SM_Fontaine_Corrompue_V2), InteractRange (box), HoleTrigger (box)

## Variables
| Nom | Type | Notes |
|---|---|---|
| bCollapsed | bool | reflet de WorldState |
| bFalling | bool | anti-reentree pendant la chute |
| FeatureID | Name | "C2a_F2_Effondre" |
| ArrivalActor | Actor (instance) | point d'arrivee (Arene_Arrivee_Heros) |

## Graphe
- BeginPlay : bind GameMode.OnGameLoaded -> RefreshFromWorldState (IsFeatureUnlocked(FeatureID) -> ApplyCollapsed)
- PlayCollapse (point d'entree unique) : stop mouvement, input coupe, camera shake, fondu 0.8 s, UnlockFeature, ApplyCollapsed, teleport, fondu retour, input, GameMode.AutoSave
- ReceiveActorBeginOverlap : deja effondre + joueur -> PlayCollapse (retomber dans le trou) ; InteractRange coupe apres effondrement
- Interact -> PlayCollapse ; GetInteractPrompt : "Activer" ou vide

## Intentions
La future cinematique se branche dans PlayCollapse, sans toucher aux appelants.

## Dependances
**Appelle** : WorldState, GameMode (OnGameLoaded, AutoSave) ; **Appele par** : PlayerController (IA_Interact)
