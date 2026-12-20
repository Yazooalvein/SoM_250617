# BP_EssenceDrop -- Snapshot

**Path UE5 :** `/Game/Systems/Essence/BP_EssenceDrop`
**Parent :** Actor
**Dernier snapshot :** 21/12/2026 -- SYS-EssenceDrop

---

## Role

Drop passif au sol spawne a la mort du HERO. Le joueur doit se deplacer pour le recuperer.
Distinct de BP_EssenceOrb (actif, mort ennemi).

## Composants

- SphereComponent (root, OverlapAllDynamic)
- StaticMeshComponent (NoCollision obligatoire)
- PointLight

## Variables

| Nom | Type | Notes |
|---|---|---|
| EssenceValue | int64 | Valeur a transferer au pickup |
| bCanBePickedUp | bool | Active apres Delay 1.5s en BeginPlay |

## EventGraph

- **BeginPlay :** Delay(1.5s) -> SET bCanBePickedUp=true
- **ActorBeginOverlap :** Branch(bCanBePickedUp) -> Cast HC -> AttributeSetRef -> GetStatValue(EssenceValue) + valeur drop -> SetStatValue(EssenceValue) -> DestroyActor

## Dependances

**Appelle :** BP_AttributeSet_Base (GetStatValue + SetStatValue)
**Spawn par :** BP_SoM_GameMode.RespawnPendingEssenceDrop (appelee par PC.OnHeroDied et ApplyLoadedSave) -- jamais directement

## Notes techniques

- StaticMesh NoCollision OBLIGATOIRE (sinon bloque le joueur)
- bCanBePickedUp + Delay 1.5s OBLIGATOIRE (sinon pickup immediat avant que le drop soit visible)
- EssenceValue configurable a la creation (SpawnActor -> SET EssenceValue)
- MORT HERO UNIQUEMENT -- ne pas utiliser pour les drops ennemis (utiliser BP_EssenceOrb)

## Mise a jour 21/12/2026 -- SYS-EssenceDrop
- Le drop n'est plus qu'un REFLET de BP_WorldStateComponent.PendingEssence* (source de verite, persiste dans la save) ; GameMode.RespawnPendingEssenceDrop detruit les drops existants puis recree celui de la carte courante (EssenceValue = PendingEssenceAmount)
- ActorBeginOverlap : (bCanBePickedUp) cast heros -> SetStatValue("EssenceValue", Essence + EssenceValue) -> WorldState.ClearEssenceDrop -> GameMode.AutoSave -> DestroyActor ; les 3 PrintString de debug sont retires
- Un seul drop a la fois : une 2e mort remplace le drop (meme a 0 Essence)
