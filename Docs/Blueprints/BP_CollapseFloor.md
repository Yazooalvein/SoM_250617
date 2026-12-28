# BP_CollapseFloor -- Snapshot

**Path UE5** : `/Game/Systems/World/BP_CollapseFloor`
**Parent** : Actor ; **Interface** : BPI_Interactable
**Role** : sol qui s'effondre sous la fontaine brisee et envoie le heros dans l'arene (MAP-Mantis).
**Dernier snapshot** : 28/12/2026 -- recit lot 3

## Composants
Root, SlabMesh, HoleMesh (masque), FountainProp (SM_Fontaine_Corrompue_V2), InteractRange (box), HoleTrigger (box)

## Variables
| Nom | Type | Notes |
|---|---|---|
| bCollapsed | bool | reflet de WorldState |
| bFalling | bool | anti-reentree pendant la chute |
| FeatureID | Name | "C2a_F2_Effondre" |
| bCine / Lecteur | bool / LevelSequencePlayer | scene en cours |
| FontaineArene / PretresseArene | Actor (instance) | caches pendant la scene |
| ArrivalActor | Actor (instance) | point d'arrivee (Arene_Arrivee_Heros) |

## Graphe
- BeginPlay : bind GameMode.OnGameLoaded -> RefreshFromWorldState (IsFeatureUnlocked(FeatureID) -> ApplyCollapsed)
- PlayCollapse (point d'entree unique) : stop mouvement, input coupe ; 1re fois -> LancerCinematique, sinon secousse + fondu -> Atterrir
- LancerCinematique : PlacerHeros, MontrerScene(false), LS_ChuteF2, 13,3 s -> FinCinematique (aussi Espace / bouton bas au Tick)
- Atterrir : UnlockFeature, ApplyCollapsed, PlacerHeros, fondu retour, input, AutoSave
- ReceiveActorBeginOverlap : deja effondre + joueur -> PlayCollapse (retomber dans le trou) ; InteractRange coupe apres effondrement
- Interact -> PlayCollapse ; GetInteractPrompt : "Activer" ou vide

## Intentions
Sequence generee par Art/Pipeline/auto/ue/cine_chute.py : relancer ecrase les retouches faites a la main.

## Dependances
**Appelle** : WorldState, GameMode (OnGameLoaded, AutoSave) ; **Appele par** : PlayerController (IA_Interact)
