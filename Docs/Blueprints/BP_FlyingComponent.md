# BP_FlyingComponent -- Snapshot

**Role** : Vrai vol d'un ennemi (Character) : mode Flying, deplacement contraint au plan horizontal, altitude tenue chaque frame au-dessus du sol. Generique, aucun code propre a un mob.
**Path UE5** : /Game/Characters/Enemies/Components/BP_FlyingComponent
**Type** : ActorComponent
**Jalon** : ENEMY-Types (17/12/2026, cree)

---

## Variables

| Nom | Defaut | Notes |
|---|---|---|
| HoverHeight | 80 | Hauteur du bas de la capsule au-dessus du sol (cm) |
| AltitudeInterpSpeed | 4 | FInterpTo vers l'altitude cible |
| TraceDistance | 1500 | Longueur du rayon qui cherche le sol |
| bFlying | false | Vrai de BeginPlay a Land |

## Events / fonctions

| Nom | Role |
|---|---|
| ReceiveBeginPlay | Owner Character : SetMovementMode(Flying), PlaneConstraintNormal (0,0,1) + PlaneConstraintEnabled, bFlying |
| ReceiveTick | Si bFlying : LineTraceSingle (Visibility, ignore le porteur) vers le bas depuis la capsule ; Z cible = sol + HoverHeight + demi-hauteur de capsule ; capsule K2_SetWorldLocation (sweep) en FInterpTo |
| Land | bFlying false, contrainte de plan coupee, bRunPhysicsWithNoController true, SetMovementMode(Falling) : le corps tombe a la mort |
| SetHoverHeight(NewHeight) | Change l'altitude cible (pique, envol), rejointe en douceur par le Tick |

## Intentions et gotchas

- Le chemin de navigation reste celui du sol (NavMesh) : la contrainte de plan retire la composante verticale du deplacement, et le composant est seul maitre de l'altitude.
- KillMeNow de BP_Enemy_Base detache le controleur : sans bRunPhysicsWithNoController le corps resterait suspendu en l'air.
- Utilise par BP_Enemy_Dardelle (KillMeNow surcharge appelle Land).

## Dettes actives

- Pas encore de pique en vol (SetHoverHeight pendant la piqure) : la piqure touche a distance (ContactHitRange 200)
