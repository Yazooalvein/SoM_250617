# BP_Enemy_Dardelle -- Snapshot

**Role** : Mob guepe volante, fragile et rapide : piqure au contact, dard tire a tete chercheuse a distance. Vrai vol (BP_FlyingComponent).
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_Dardelle
**Parent** : BP_Enemy_Base (copie de BP_Enemy_Lapyn)
**Interfaces** : BPI_EnemyEvents (HandleBossEvent) + celles de BP_Enemy_Base
**Jalon** : ART-Mobs (17/12/2026, cree) ; ENEMY-Types (17/12/2026, vol, patterns, dard tire)

---

## Reglages (CDO et composants herites)

- SkeletalMesh = SK_Dardelle, AnimClass = ABP_Dardelle, Z -45, yaw -90 ; Widget_HealthBar Z 70
- Capsule 40 / 45, MaxWalkSpeed 380
- Vol : composant Flying (BP_FlyingComponent, HoverHeight 80) : mode Flying, deplacement contraint au plan horizontal, altitude = sol + 80 + demi-capsule (centre a 125 cm sur sol plat)
- BeginPlay : bOrientRotationToMovement false, bUseControllerDesiredRotation true (fait face a sa cible via le focus IA)
- EnemyStats.ProgressionTable = DT_Prog_Dardelle
- EnemyName "Dardelle", AttackRadius 180, ContactHitRange 200, LockDotOffset 30, WeaponClass None, BehaviorTree BT_Enemy_Patterns
- AttackMontage AM_Dardelle_Sting (n'est plus lu), HitMontage AM_Dardelle_Hit, DeathMontage AM_Dardelle_Death

## Attaques (ENEMY-Types)

- Composant EnemyPatterns (BP_EnemyPatternComponent), variable Patterns :
  - Piqure 0-200, cooldown 1.4, poids 2 : AM_Dardelle_Sting (AN_EnemyContactHit)
  - Dard 250-1000, cooldown 5, poids 3 : AM_Dardelle_Shoot (AN_EnemyEvent "Shoot" a f20)
- ShotDamageMul 0.8 (degats du dard = Attaque x 0.8), StingerRegrowTime 1.5 s

## Events / fonctions

| Nom | Role |
|---|---|
| ReceiveBeginPlay | parent, rotation par controleur, EnemyPatterns.Init(SkeletalMesh, Patterns) |
| KillMeNow (surcharge) | StopPattern, Flying.Land (chute au sol), parent.KillMeNow |
| HandleBossEvent (BPI_EnemyEvents) | "Shoot" -> ShootStinger, HideBoneByName(stinger), Delay StingerRegrowTime, UnHideBoneByName(stinger) |
| ShootStinger | BP_EnemyProjectile_Homing depuis l'os stinger, oriente vers le heros, Damage = Attaque x ShotDamageMul |

## Assets lies (/Game/Art/Mobs/Dardelle/)

| Asset | Detail |
|---|---|
| ABP_Dardelle | Copie d'ABP_Lapyn (squelette remplace) : TwoWayBlend A_Dardelle_Idle / A_Dardelle_Fly (alpha Speed 0-100) ; Slot DefaultSlot |
| AM_Dardelle_Sting | 1.53 s, AN_EnemyContactHit a f22 (0.733 s), piste "Enemy" |
| AM_Dardelle_Hit | 0.6 s |
| AM_Dardelle_Death | 1.67 s, EnableAutoBlendOut = false (reste au sol sur le flanc) |
| AM_Dardelle_Shoot | 1.33 s (A_Dardelle_Attack_Shoot, 40 i) : abdomen replie sous le corps, dard vers l'avant ; AN_EnemyEvent "Shoot" a f20 (0.667 s), piste "Enemy" |
| DT_Prog_Dardelle (/Game/Characters/Enemies/Data) | niv 1/2/3 : PV 40/52/68, Attaque 6/7/9, Defense 0/0/1, Resistance 3/4/5, EssenceDrop 12/16/22 |
| SK_Dardelle | 9 000 tris, 1,18 m de long ; os root > body > thorax / head / abdomen (> stinger) / wing_l / wing_r |

Sources : Art/Source/Dardelle/ (concept, scripts, gen_anims_dardelle.py -> anims_dardelle.json) ; .blend dans C:\AI\Blender\Dardelle\

## Gotchas

- Depuis ENEMY-Types les clips n'ont plus de vol stationnaire (HOVER = 0 dans gen_anims_dardelle.py) : l'altitude est tenue en jeu par BP_FlyingComponent ; la mort coupe le vol (Land -> Falling, bRunPhysicsWithNoController) et le corps tombe
- Os stinger (poids : pointe de l'abdomen, y > 0,37, z < 0,26) : masque au tir, il repousse apres StingerRegrowTime
- Place via BP_EnemySpawnPoint ; carte de test /Game/Maps/Test/L_MobsTest (Spawn_Dardelle_Test)
- Valeurs de portee, vitesse et stats provisoires (pas encore jouees par Nico)

## Dettes actives

- Pas de son (bourdonnement) ni de VFX -> C2
- Equilibrage -> SYS-ZoneLevel
