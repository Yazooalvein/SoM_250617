# BP_Enemy_Sporgnon -- Snapshot

**Role** : Mob champignon trapu et lent : coup de tete au contact, nuage de spores a distance.
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_Sporgnon
**Parent** : BP_Enemy_Base (copie de BP_Enemy_Lapyn)
**Interfaces** : BPI_EnemyEvents (HandleBossEvent) + celles de BP_Enemy_Base
**Jalon** : ART-Mobs (17/12/2026, cree) ; ENEMY-Types (17/12/2026, patterns + spores)

---

## Reglages (CDO et composants herites)

- SkeletalMesh = SK_Sporgnon, AnimClass = ABP_Sporgnon, Z -55, yaw -90 ; Widget_HealthBar Z 85
- Capsule 45 / 55, MaxWalkSpeed 220
- EnemyStats.ProgressionTable = DT_Prog_Sporgnon
- EnemyName "Sporgnon", AttackRadius 160, ContactHitRange 170, LockDotOffset 40, WeaponClass None, BehaviorTree BT_Enemy_Patterns
- AttackMontage AM_Sporgnon_Headbutt (n'est plus lu : BT_Enemy_Patterns n'utilise pas PerformAttack), HitMontage AM_Sporgnon_Hit, DeathMontage AM_Sporgnon_Death

## Attaques (ENEMY-Types)

- Composant EnemyPatterns (BP_EnemyPatternComponent), variable Patterns (S_EnemyPattern) :
  - Coup de tete 0-170, cooldown 1.2, poids 2 : AM_Sporgnon_Headbutt (AN_EnemyContactHit -> DoContactHit)
  - Spores 230-450, cooldown 12, poids 3 : AM_Sporgnon_Spores (AN_EnemyEvent "Spores" a f20)
- SporeDamageMul 0.4 : degats par tick du nuage = Attaque x 0.4

## Events / fonctions

| Nom | Role |
|---|---|
| ReceiveBeginPlay | parent, puis EnemyPatterns.Init(SkeletalMesh, Patterns) |
| HandleBossEvent (BPI_EnemyEvents) | "Spores" -> SpawnSporeCloud |
| SpawnSporeCloud | BP_SporeCloud sur le Sporgnon (Owner/Instigator = self), Damage = Attaque x SporeDamageMul |

## Assets lies (/Game/Art/Mobs/Sporgnon/)

| Asset | Detail |
|---|---|
| ABP_Sporgnon | Copie d'ABP_Lapyn (squelette remplace) : TwoWayBlend A_Sporgnon_Idle / A_Sporgnon_Walk (alpha Speed 0-100) ; Slot DefaultSlot |
| AM_Sporgnon_Headbutt | 1.4 s, AN_EnemyContactHit a f19 (0.633 s), piste "Enemy" |
| AM_Sporgnon_Hit | 0.6 s |
| AM_Sporgnon_Death | 1.6 s, EnableAutoBlendOut = false |
| AM_Sporgnon_Spores | 1.6 s (A_Sporgnon_Attack_Spores, 48 i) : ecrasement puis chapeau qui se secoue, AN_EnemyEvent "Spores" a f20 (0.667 s), piste "Enemy" |
| DT_Prog_Sporgnon (/Game/Characters/Enemies/Data) | niv 1/2/3 : PV 70/90/115, Attaque 5/6/8, Defense 1/2/3, Resistance 3/4/6, EssenceDrop 12/16/22 |
| SK_Sporgnon | 8 000 tris, 1,1 m ; os root > body > body_squash / cap / foot_l / foot_r |

Sources : Art/Source/Sporgnon/ (concept, scripts t01-t12, anims_sporgnon.json) ; .blend dans C:\AI\Blender\Sporgnon\

## Gotchas

- Place via BP_EnemySpawnPoint ; carte de test /Game/Maps/Test/L_MobsTest (Spawn_Sporgnon_Test)
- Valeurs de portee, vitesse et stats provisoires (pas encore jouees par Nico)

## Dettes actives

- Pas de son ni de VFX (spores prevues au design, non faites) -> C2
- Equilibrage -> SYS-ZoneLevel
