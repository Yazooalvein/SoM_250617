# BP_Enemy_Dardelle -- Snapshot

**Role** : Mob guepe volante (piqure en pique au contact), fragile et rapide.
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_Dardelle
**Parent** : BP_Enemy_Base (copie de BP_Enemy_Lapyn, EventGraph vide, tout par parametrage)
**Jalon** : ART-Mobs (17/12/2026, cree)

---

## Reglages (CDO et composants herites)

- SkeletalMesh = SK_Dardelle, AnimClass = ABP_Dardelle, Z -80, yaw -90 ; Widget_HealthBar Z 100
- Capsule 40 / 80 (haute : couvre le vol stationnaire), MaxWalkSpeed 380 ; marche au sol cote moteur (CharacterMovement Walking + NavMesh), le vol est purement visuel
- EnemyStats.ProgressionTable = DT_Prog_Dardelle
- EnemyName "Dardelle", AttackRadius 180, ContactHitRange 200, LockDotOffset 30, WeaponClass None, BehaviorTree BT_Enemy_Base (herite)
- AttackMontage AM_Dardelle_Sting, HitMontage AM_Dardelle_Hit, DeathMontage AM_Dardelle_Death

## Assets lies (/Game/Art/Mobs/Dardelle/)

| Asset | Detail |
|---|---|
| ABP_Dardelle | Copie d'ABP_Lapyn (squelette remplace) : TwoWayBlend A_Dardelle_Idle / A_Dardelle_Fly (alpha Speed 0-100) ; Slot DefaultSlot |
| AM_Dardelle_Sting | 1.53 s, AN_EnemyContactHit a f22 (0.733 s), piste "Enemy" |
| AM_Dardelle_Hit | 0.6 s |
| AM_Dardelle_Death | 1.67 s, EnableAutoBlendOut = false (reste au sol sur le flanc) |
| DT_Prog_Dardelle (/Game/Characters/Enemies/Data) | niv 1/2/3 : PV 40/52/68, Attaque 6/7/9, Defense 0/0/1, Resistance 3/4/5, EssenceDrop 12/16/22 |
| SK_Dardelle | 9 000 tris, 1,18 m de long ; os root > body > thorax / head / abdomen / wing_l / wing_r |

Sources : Art/Source/Dardelle/ (concept, scripts, gen_anims_dardelle.py -> anims_dardelle.json) ; .blend dans C:\AI\Blender\Dardelle\

## Gotchas

- Vol stationnaire (0,55 m) dans les clips, pas dans le mesh : le repos du squelette est au sol
- Place via BP_EnemySpawnPoint ; carte de test /Game/Maps/Test/L_MobsTest (Spawn_Dardelle_Test)
- Valeurs de portee, vitesse et stats provisoires (pas encore jouees par Nico)

## Dettes actives

- Pas de son (bourdonnement) ni de VFX -> C2
- Equilibrage -> SYS-ZoneLevel
