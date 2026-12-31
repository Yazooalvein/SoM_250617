# BP_JewelPassage -- Snapshot

**Path UE5** : `/Game/Systems/World/BP_JewelPassage` ; **Parent** : BP_Shortcut_Base
**Dernier snapshot** : 31/12/2026 (MAP-Mines, cree)
**Role** : evenement unique a l'approche du heros : secousse, le Jewel traverse, des blocs tombent sous physique.

## Variables (instance)
Debris (acteurs StaticMeshActor mobiles), Bete (SkeletalMeshActor cache), BeteDepart / BeteArrivee, DureeBete, Delai, Rayon, Impulsion, bNePasSauver (carte de test) ; ShortcutID herite.

## Graphe
- BeginPlay : parent (relit WorldState) ; acteur cache, DoorMesh et InteractRange sans collision
- Tick : heros a moins de Rayon -> MarkShortcutOpened + AutoSave (sauf bNePasSauver) -> PlayOpen
- PlayOpen : secousse ; apres Delai les debris ignorent Pawn / Camera / Visibility et tombent, masques apres 4 s ; en parallele la Bete va du depart a l'arrivee
- ApplyOpenedInstant : debris masques, sans collision

## Gotchas
- Debris : mobiles, `can_ever_affect_navigation` faux (sinon le navmesh reste coupe apres la casse)
