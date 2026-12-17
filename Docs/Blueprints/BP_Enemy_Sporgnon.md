# BP_Enemy_Sporgnon -- Snapshot

**Role** : Mob champignon (coup de tete au contact), trapu et lent.
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_Sporgnon
**Parent** : BP_Enemy_Base (copie de BP_Enemy_Lapyn, EventGraph vide, tout par parametrage)
**Jalon** : ART-Mobs (17/12/2026, cree)

---

## Reglages (CDO et composants herites)

- SkeletalMesh = SK_Sporgnon, AnimClass = ABP_Sporgnon, Z -55, yaw -90 ; Widget_HealthBar Z 85
- Capsule 45 / 55, MaxWalkSpeed 220
- EnemyStats.ProgressionTable = DT_Prog_Sporgnon
- EnemyName "Sporgnon", AttackRadius 160, ContactHitRange 170, LockDotOffset 40, WeaponClass None, BehaviorTree BT_Enemy_Base (herite)
- AttackMontage AM_Sporgnon_Headbutt, HitMontage AM_Sporgnon_Hit, DeathMontage AM_Sporgnon_Death

## Assets lies (/Game/Art/Mobs/Sporgnon/)

| Asset | Detail |
|---|---|
| ABP_Sporgnon | Copie d'ABP_Lapyn (squelette remplace) : TwoWayBlend A_Sporgnon_Idle / A_Sporgnon_Walk (alpha Speed 0-100) ; Slot DefaultSlot |
| AM_Sporgnon_Headbutt | 1.4 s, AN_EnemyContactHit a f19 (0.633 s), piste "Enemy" |
| AM_Sporgnon_Hit | 0.6 s |
| AM_Sporgnon_Death | 1.6 s, EnableAutoBlendOut = false |
| DT_Prog_Sporgnon (/Game/Characters/Enemies/Data) | niv 1/2/3 : PV 70/90/115, Attaque 5/6/8, Defense 1/2/3, Resistance 3/4/6, EssenceDrop 12/16/22 |
| SK_Sporgnon | 8 000 tris, 1,1 m ; os root > body > body_squash / cap / foot_l / foot_r |

Sources : Art/Source/Sporgnon/ (concept, scripts t01-t12, anims_sporgnon.json) ; .blend dans C:\AI\Blender\Sporgnon\

## Gotchas

- Place via BP_EnemySpawnPoint ; carte de test /Game/Maps/Test/L_MobsTest (Spawn_Sporgnon_Test)
- Valeurs de portee, vitesse et stats provisoires (pas encore jouees par Nico)

## Dettes actives

- Pas de son ni de VFX (spores prevues au design, non faites) -> C2
- Equilibrage -> SYS-ZoneLevel
