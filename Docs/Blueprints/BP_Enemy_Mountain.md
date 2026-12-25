# Ennemis de la montagne -- Snapshot (25/12/2026, ENEMY-Mountain)

**Path UE5** : `/Game/Characters/Enemies/Blueprints/BP_Enemy_Loup`, `BP_Enemy_Blob`, `BP_Enemy_Taupe` ; `/Game/Characters/Enemies/Components/BP_AttackMoveComponent`
**Origine** : Loup = copie de BP_Enemy_Sporgnon + composant ; Blob et Taupe = copies du Loup
**Art** : ABP et montages dans `/Game/Art/Mobs/{Loup,Blob,Taupe}` ; stats DT_Prog_[mob] niveaux 4-6

## BP_AttackMoveComponent
- Fonctions : Leap(AirTime, MaxDistance, StopShort, Radius, DamageMul, Unblockable), DoImpact, Cancel, StartCharge(Speed, Duration, Radius, DamageMul), EndCharge, ChargeStep
- Variables : bLeaping, bImpactUnblockable, LeapRadius, LeapDamageMul, bCharging, bChargeHit, ChargeLeft, ChargeSpeed, ChargeRadius, ChargeDamageMul, ChargeDir
- Gotcha : BeginPlay met freinage et friction en l'air du proprietaire a 0 (sinon bond trop court) et lie LandedDelegate

## Mobs
| Mob | Variables | Fonctions | Patterns (portee, cd, poids) |
|---|---|---|---|
| Loup | Patterns, HowlRadius 1500 | CallPack | Morsure 0-180, 1.4, 3 ; Bond 250-800, 6, 3 ; Hurlement 350-1500, 25, 1 |
| Blob | Patterns, bCanSplit, bIsClone, SpitDamageMul 0.8 | Spit, SpawnClone | Saut 0-450, 3, 3 ; Crachat 300-900, 5, 2 |
| Taupe | Patterns, DirtDamageMul 0.6 | ThrowDirt | Griffe 0-200, 1.8, 3 ; Jet de terre 250-800, 7, 2 ; Roulade 350-800, 9, 3 |

## Intentions et gotchas
- Evenements de montage (BPI_EnemyEvents.HandleBossEvent) : LeapTakeoff, Howl, Spit, Dirt, RollStart, RollEnd
- Blob : dedoublement une seule fois a <= 50 % PV ; le clone a les PV restants, ni essence ni DropID, detruit au reset du monde
- Taupe : pas de montage de coup recu (poise)

## Dependances
Poses par BP_EnemySpawnPoint ; BP_EnemyPatternComponent ; DT_Item / DT_EnemyDrops (Loup_, Blob_, Taupe_) ; BP_EnemyProjectile_Homing (guidage coupe)

## Dettes
Voir Dettes.md (ENEMY-Mountain)
