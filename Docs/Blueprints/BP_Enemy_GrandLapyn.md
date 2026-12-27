# BP_Enemy_GrandLapyn -- Snapshot

**Role** : Mini-boss facultatif de C2a (haut de L_C2a_VillageExit), Lapyn x3.
**Path UE5** : /Game/Characters/Enemies/Blueprints/BP_Enemy_GrandLapyn
**Parent** : BP_Enemy_Lapyn
**Jalon** : ENEMY-MiniBoss (24/12/2026, cree)

---

## Composants et variables

| Nom | Notes |
|---|---|
| EnemyPatterns | BP_EnemyPatternComponent (ajoute) ; BehaviorTree BT_Enemy_Patterns ; interface BPI_EnemyEvents |
| Surcharges | Capsule echelle 3 ; EnemyStats.ProgressionTable = DT_Prog_GrandLapyn ; CharacterMovement : freinage et friction en l'air a 0 |
| CDO | EnemyLevel 5, EnemyName "Grand Lapyn", ContactHitRange 330, KnockbackStrength 0, HitMontage vide (pas d'interruption), DropID GrandLapyn (aucune ligne) |
| BossID | MiniBoss_GrandLapyn (WorldState.DefeatedBossIDs) |
| LootItemID | Mat_CrocVenimeux |
| LeapAirTime / LeapMaxDistance / LeapRadius / LeapDamageMul | 0.8 / 1200 / 350 / 1.2 |
| Patterns | Croc 0-300 (cd 2.5, poids 2) AM_GrandLapyn_VenomBite ; Saut 250-1200 (cd 7, poids 3, vitesse 0.5) AM_GrandLapyn_Leap |
| HomeTransform / bLeaping | Retour au depart / saut en cours |

## Events / fonctions

| Nom | Role |
|---|---|
| BeginPlay | parent ; HomeTransform ; Patterns.Init ; bind GameMode.OnWorldReset / OnGameLoaded ; RemoveIfDefeated |
| HandleWorldReset | StopPattern, PV au max, effets purges, retour au depart |
| HandleBossEvent | VenomBite -> DoVenomBite ; LeapTakeoff -> DoLeapTakeoff |
| DoVenomBite | DoContactHit puis Poison (puissance 1 + 0,1 x (niveau - 1)) si le heros est a portee, devant et non invincible |
| DoLeapTakeoff / OnLanded / DoLeapImpact | Bond balistique (GetGravityZ), atterrit 150 avant le heros ; degats Attaque x 1.2 avec tag Unblockable pose le temps du coup |
| Effets (27/12) | DoLeapImpact : onde au sol (BPFL_CombatFX.SpawnShockwave, LeapRadius) |
| KillMeNow | MarkBossDefeated, AddItem, bandeau UI_TutorialMessage, AutoSave, parent |

## Dependances

- **Utilise** : BP_WorldStateComponent, BP_InventoryComponent, BP_StatusEffectComponent, BP_EnemyPatternComponent, BP_SoM_GameMode
- Place en instance dans la carte (pas de BP_EnemySpawnPoint)

## Dettes actives

- Reste parfois fige (voir Docs/Dettes.md)
- Pas de son ni de VFX ; saut sans signal au sol
