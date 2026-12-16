# BP_Enemy_Boss1 -- Snapshot (Mante de quartz)

**Role** : Premier boss (tutoriel) : Fauche, Bond sismique, Eclats en phase 2. Design : Docs/Architecture/Boss1_Design.md
**Path UE5** : /Game/Characters/Enemies/Boss/BP_Enemy_Boss1
**Parent** : BP_Enemy_Boss_Base
**Jalon** : ENEMY-Boss1 (16/12/2026, cree)

---

## Reglages (surcharges propres a Boss1)

- SkeletalMesh = SK_Boss1, AnimClass = ABP_Boss1 (Idle/Walk par vitesse + slot DefaultSlot), Z -200
- Capsule 200 / 120, MaxWalkSpeed 250
- EnemyStats.ProgressionTable = DT_Prog_Boss1 (niveau 5 : PV 400, Attaque 14, Defense 4, EssenceDrop 500)
- CDO : EnemyLevel 5, BossID Boss1_Mante, bHeroCannotDie true, EnemyName "Mante de quartz", LockDotOffset 150, BehaviorTree BT_Boss1, DeathMontage AM_Boss1_Death, WeaponClass None

Patterns (CDO) :

| Pattern | Portee | Cooldown | Poids | Phase min | Montage |
|---|---|---|---|---|---|
| Fauche | 0-350 | 2.5 | 2 | 1 | AM_Boss1_Sweep (SweepHit f28) |
| BondSismique | 350-1200 | 6 | 1 | 1 | AM_Boss1_Leap (LeapTakeoff f18, LeapImpact f42) |
| Eclats | 400-1500 | 8 | 1.5 | 2 | AM_Boss1_Cast (SpawnShards f30) |

## Variables et fonctions (regenerees depuis le graphe)

| Nom | Role |
|---|---|
| SweepRange 420 / SweepDamageMul 1.0 | Fauche : distance 2D + cone (dot >= 0.5) |
| LeapAirTime 0.8 / LeapMaxDistance 1200 / LeapImpactRadius 300 / LeapDamageMul 1.3 | Bond : LaunchCharacter vers le heros, degats de zone a l'impact + camera shake |
| ShardDamageMul 0.8 | Eclats : 3 BP_Boss1_Shard (-20, 0, +20 degres) |
| HandleBossEvent (BPI_BossEvents) | SweepHit / LeapTakeoff / LeapImpact / SpawnShards |
| DamageHero(mult) / DoSweepHit / DoLeapTakeoff / DoLeapImpact / SpawnShard(Yaw) | Degats = Attaque x mult via BPI_TakeDamage.ReceiveDamage |

**BP_Boss1_Shard** (/Game/Characters/Enemies/Boss/Boss1/) : sphere r35 + cone placeholder, ProjectileMovement 900, duree 4 s, touche le heros une fois puis se detruit ; Damage pose par le boss.

## Gotchas

- Les degats sont appliques par AnimNotify (AN_BossEvent, piste "Boss" des montages) et non par collision d'arme.
- Equilibrage C1 : un heros immobile perd 100 PV en ~15 s (Fauche toutes les 2.5 s) -> a regler a l'oeil.

## Dettes actives

- Mesh des eclats placeholder (cone moteur)
- Valeurs de degats / cooldowns a affiner en jeu
