# BP_Enemy_Lapyn -- Snapshot

**Role** : Mob de base C1 (tete-lapin, morsure au contact).
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_Lapyn
**Parent** : BP_Enemy_Base (EventGraph vide, tout par parametrage)
**Jalon** : MAP-C1Level (16/12/2026, cree)

---

## Reglages (CDO et composants herites)

- SkeletalMesh = SK_Lapyn, AnimClass = ABP_Lapyn, Z -52, yaw -90 ; Widget_HealthBar Z 80
- Capsule 45 / 52, MaxWalkSpeed 300
- EnemyStats.ProgressionTable = DT_Prog_Lapyn
- EnemyName "Lapyn", AttackRadius 150, ContactHitRange 150, LockDotOffset 30, WeaponClass None, BehaviorTree BT_Enemy_Base (herite)
- AttackMontage AM_Lapyn_Bite, HitMontage AM_Lapyn_Hit, DeathMontage AM_Lapyn_Death

## Assets lies (/Game/Art/Mobs/Lapyn/)

| Asset | Detail |
|---|---|
| ABP_Lapyn | Speed (VSizeXY de la velocite) ; TwoWayBlend Idle/Hop (alpha MapRangeClamped 0-100) ; Slot DefaultSlot |
| AM_Lapyn_Bite | 1.33 s, AN_EnemyContactHit a f18 (0.6 s), piste "Enemy" |
| AM_Lapyn_Hit | 0.6 s |
| AM_Lapyn_Death | 1.6 s, EnableAutoBlendOut = false (reste au sol) |
| DT_Prog_Lapyn (/Game/Characters/Enemies/Data) | S_EnemyStatsRow ; niv 1/2/3 : PV 50/65/85, Attaque 4/5/7, Defense 0/1/2, Resistance 3/4/6, EssenceDrop 10/14/18 |
| AN_EnemyContactHit (/Game/Characters/Enemies/Animations) | Received_Notify : GetOwner(MeshComp) -> cast BP_Enemy_Base -> DoContactHit |

## Gotchas

- Place dans les cartes via BP_EnemySpawnPoint (reapparition) plutot qu'en instance directe
- Orientation du mesh (yaw -90) reprise du pipeline Boss1 : valide en jeu

## Dettes actives

- Pas de son ni de VFX de morsure / mort -> C2
- Equilibrage a l'oeil (degats, portee, vitesse) -> C2
