# BP_Fountain_Actor -- Snapshot

**Path UE5 :** `/Game/Systems/Save/BP_Fountain_Actor`
**Parent :** Actor
**Noeuds totaux :** 28 (EventGraph)
**Dernier snapshot :** 07/06/2026 -- UI-FountainMenu

---

## Composants

| Composant | Type | Notes |
|---|---|---|
| PointLight | PointLightComponent | Feedback visuel proximite + activation |
| (Mesh, Collision) | Definis dans UserConstructionScript | Non listes par MCP |

## Variables

| Nom | Type | Valeur defaut | Notes |
|---|---|---|---|
| bPlayerInRange | bool | false | Track presence joueur dans la sphere |

> Note : FountainID est sur BP_FountainComponent, PAS sur cet Actor.

## Interfaces implementees

- **BPI_Interactable** : Event Interact(Instigator: BP_SoM_PlayerController_C*)

## EventGraph -- Events

### Event BeginPlay
- Deconnecte (then=0). Aucune logique au BeginPlay.

### Event ActorBeginOverlap
1. Cast to BP_SoM_HeroCharacter (si echec : ignore)
2. Set bPlayerInRange = true
3. GetComponentByClass(BP_FountainComponent)
4. Get bIsActivated -> Branch
   - **TRUE** (deja activee) : Set Intensity **2000** + Set Color **orange chaud** `(R=1.0, G=0.625, B=0.0)`
   - **FALSE** (pas encore activee) : Set Intensity **500** + Set Color **bleu** `(R=0.3, G=0.5, B=1.0)`

### Event ActorEndOverlap
1. Cast to BP_SoM_HeroCharacter (si echec : ignore)
2. Set bPlayerInRange = false
3. Set Intensity **500** + Set Color **bleu** `(R=0.3, G=0.5, B=1.0)`

### Event Tick
- Deconnecte (then=0). Dead code : contient un GetComponentByClass -> OnPlayerInteract orphelin.

### Event Interact (From BPI_Interactable)
1. GetComponentByClass(BP_FountainComponent)
2. Call OnPlayerInteract (sur FountainComponent)

## Dependances

**Contient :** BP_FountainComponent (GetComponentByClass)
**Implemente :** BPI_Interactable
**Appelle :** BP_FountainComponent.OnPlayerInteract
**Appele par :** BP_SoM_PlayerController (via BPI_Interactable message)

## Notes techniques

- FountainID : sur BP_FountainComponent, pas sur cet Actor -- renseigner dans le Details panel de l'instance FountainComponent
- PointLight colors : bleu = inactive/idle, orange = activee (repos possible)
- Tick dead code a nettoyer (GetComponentByClass orphelin) -- faible priorite
- La logique metier (bIsActivated, save, UI) est entierement dans BP_FountainComponent

## Mise a jour 16/12/2026 -- MAP-C1Level (fontaine contextuelle)

- Variable **RequiredBossID** (Name, Instance Editable, defaut None) : si renseignee, la fontaine reste cachee et sans collision tant que ce boss n'est pas vaincu
- BeginPlay (si RequiredBossID != None) : bind GameMode.OnGameLoaded -> RefreshAvailability, bind WorldState.OnBossDefeated -> HandleBossDefeated, RefreshAvailability
- RefreshAvailability : IsBossDefeated(RequiredBossID) -> SetActorHiddenInGame(non vaincu) + SetActorEnableCollision(vaincu)
- Usage : Fountain_C1_Boss1 (RequiredBossID = Boss1_Mante) au centre de l'arene de L_C1_Zone01


## Mise a jour 22/12/2026 -- ART-Fontaines (remplace les descriptions de lumiere et de Tick ci-dessus)

**Composants** : FountainMesh (SM_Prop_FontaineCorrompue, porte la collision), MeshSacred, WaterPool (cylindre moteur aplati), WaterJets, Sparkles, SphereInteraction (150), PointLight (z 200)
**Variables** : bTransition (bool), TransitionTime (float)

| Fonction / evenement | Role |
|---|---|
| ApplyLook(T) | Regle Front / VeinStrength (2 fontaines), Flow (eau), Glow (eclats), lumiere violet 500 -> dore 2000 |
| PlayActivation | 1re activation : montre tout, T = 0, bTransition |
| ShowSacred | Etat final direct (rechargement, fin de transition) ; ApplyLook(10) |
| Event Tick | Si bTransition : avance T, ApplyLook ; avance T de 1,8 x DeltaSeconds ; a T = 4,5 (2,5 s reelles) -> ShowSacred |

- Begin / EndOverlap : ne font plus que bPlayerInRange (la lumiere suit l'etat d'activation)
- Chronologie (en T ; diviser par 1,8 pour les secondes reelles) : 0-1,2 s veines ; 1,2-3,6 s front -40 -> 190 cm ; 3,2-4,2 s eau
- Materiaux et composants regeneres par `Art/Source/Prop_FontaineSacree/ue_fontaine_materiaux.py`

## MAJ 23/12/2026 (UI-InteractPrompt)
- GetInteractPrompt = "Se reposer" si FountainComponent.bIsActivated, sinon "Activer"

## MAJ 23/12/2026 (ART-V2)
- FountainMesh = SM_Fontaine_Corrompue_V2, MeshSacred = SM_Fontaine_Sacree_V2 (`/Game/Art/_V2/Fontaine/`, instances de M_Fontaine, Nanite coupe) ; graphe inchange
- ApplyLook passe par SetScalarParameterValueOnMaterials : agit sur tous les slots (cristaux et racines compris)
- Collision = celle de l'ancienne fontaine : les grandes racines ne bloquent pas

## MAJ 24/12/2026 (MAP-Mantis)
- bShowWhileLocked (bool, instance) : avec RequiredBossID, la fontaine reste visible et solide (corrompue) tant que le boss vit ; bLocked (bool) : Interact sans effet et invite vide
- Instance F2_Arene (L_C2a_VillageExit) : RequiredBossID = Boss1_Mante, FountainID = Fountain_C2a_F2, bShowWhileLocked = true

## MAJ 28/12/2026 (recit lot 3)
- Verrouiller(Verrou) : regle bLocked (utilise par BP_Fee pendant la purification)
