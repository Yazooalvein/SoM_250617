# BP_Enemy_Boss1 -- Snapshot (Mante de quartz)

**Role** : Premier boss (tutoriel) : Fauche, Bond sismique, Eclats en phase 2. Design : Docs/Architecture/Boss1_Design.md
**Path UE5** : /Game/Characters/Enemies/Boss/BP_Enemy_Boss1
**Parent** : BP_Enemy_Boss_Base
**Jalon** : ENEMY-Boss1 (16/12/2026, cree) ; QA-DettesC1 (17/12/2026, Fauche, Eclats)

---

## Reglages (surcharges propres a Boss1)

- SkeletalMesh = SK_Boss1, AnimClass = ABP_Boss1 (Idle/Walk par vitesse + slot DefaultSlot), Z -200
- Capsule 200 / 120, MaxWalkSpeed 250
- EnemyStats.ProgressionTable = DT_Prog_Boss1 (niveau 5 : PV 400, Attaque 14, Defense 4, EssenceDrop 500)
- CDO : EnemyLevel 5, BossID Boss1_Mante, bHeroCannotDie true, EnemyName "Mante de quartz", LockDotOffset 150, BehaviorTree BT_Boss1, DeathMontage AM_Boss1_Death, WeaponClass None

Patterns (CDO) :

| Pattern | Portee | Cooldown | Poids | Phase min | Montage |
|---|---|---|---|---|---|
| Fauche | 0-350 | 3.2 | 2 | 1 | AM_Boss1_Sweep (SweepHit f28) |
| BondSismique | 350-1200 | 6 | 1 | 1 | AM_Boss1_Leap (LeapTakeoff f18, LeapImpact f42) |
| Eclats | 400-1500 | 8 | 1.5 | 2 | AM_Boss1_Cast (SpawnShards f30) |

## Variables et fonctions (regenerees depuis le graphe)

| Nom | Role |
|---|---|
| SweepRange 420 / SweepDamageMul 1.0 | Fauche : distance 2D + cone (dot >= 0.5) |
| LeapAirTime 0.8 / LeapMaxDistance 1200 / LeapImpactRadius 300 / LeapDamageMul 1.3 | Bond : LaunchCharacter vers le heros, degats de zone a l'impact + camera shake |
| ShardDamageMul 0.8 | Eclats : 3 BP_Boss1_Shard (-20, 0, +20 degres) |
| HandleBossEvent (BPI_EnemyEvents) | SweepHit / LeapTakeoff / LeapImpact / SpawnShards |
| DamageHero(mult) / DoSweepHit / DoLeapTakeoff / DoLeapImpact | Degats = Attaque x mult via BPI_TakeDamage.ReceiveDamage |
| Effets (27/12) | DoLeapImpact : onde au sol ; DoSweepHit : arc 120 degres (BPFL_CombatFX) |
| SpawnShard(Yaw) | Eclat devant le boss (+150), a la hauteur du centre du heros (17/12), vise le heros + Yaw ; Damage = Attaque x ShardDamageMul |

**BP_Boss1_Shard** (/Game/Characters/Enemies/Boss/Boss1/) : sphere r35 (Hitbox) + cone placeholder (ShardMesh), ProjectileMovement (Movement) 900, gravite 0, RotationFollowsVelocity, duree 4 s, touche le heros une fois puis se detruit ; Damage pose par le boss. Tete chercheuse (17/12) : BeginPlay -> HomingTargetComponent = racine du heros, HomingAccelerationMagnitude = HomingAcceleration (3000), bIsHomingProjectile true, Delay HomingDuration (0.5 s) -> false (ligne droite, esquivable).

## Gotchas

- Les degats sont appliques par AnimNotify (AN_EnemyEvent, piste "Boss" des montages) et non par collision d'arme.
- Equilibrage : Fauche 3.2 s (17/12, essai a 4 s trop lent) ; Eclats en phase 2 a 400-1500 (jamais tires avant le 17/12 : bug de boucle de SelectPattern).

## Dettes actives

- Mesh des eclats placeholder (cone moteur)
- Valeurs de degats / cooldowns a affiner en jeu
