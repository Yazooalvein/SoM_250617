# BP_Enemy_Boss_Base -- Snapshot

**Role** : Classe de base des boss : rencontre (debut/fin), phases, patterns via BP_EnemyPatternComponent, barre de boss, mort jouee jusqu'au bout, reset a la mort du heros, boss vaincu sauvegarde.
**Path UE5** : /Game/Characters/Enemies/Boss/BP_Enemy_Boss_Base
**Parent** : BP_Enemy_Base
**Enfants** : BP_Enemy_Boss1
**Interfaces** : BPI_EnemyEvents (HandleBossEvent, implemente par l'enfant ; ex-BPI_BossEvents, ENEMY-Types) + celles de BP_Enemy_Base
**Jalon** : ENEMY-Boss1 (16/12/2026, cree) ; ENEMY-Types (17/12/2026, SetAttackTurning deplace dans BP_EnemyPatternComponent, renommages)

---

## Composants et variables (regeneres depuis le graphe)

| Nom | Type | Notes |
|---|---|---|
| BossPatterns | BP_EnemyPatternComponent | Choix et lecture des patterns ; AttackTurnRate 25 sur le template du composant |
| BossID | Name | Instance Editable ; cle de DefeatedBossIDs |
| bHeroCannotDie | bool (false) | Plancher de PV du heros a 1 pendant la rencontre (boss tutoriel) |
| Phase2Threshold | float (0.5) | Ratio PV sous lequel on passe en phase 2 |
| DeathMontage | AnimMontage | Joue en entier avant parent.KillMeNow |
| Patterns | Array S_EnemyPattern | Donnees des patterns, sur le CDO de l'enfant (voir gotchas) |
| TurnRate | float (120) | Rotation (deg/s) vers le heros hors attaque ; pendant un pattern : BossPatterns.AttackTurnRate (25) |
| Phase / bEncounterActive / HomeTransform / EncounterHero / BossBar | etat | BossBar = UI_BossBar en cours |
| CDO | | KnockbackStrength 0, bUseOverheadHealthBar false |

## Events / fonctions

| Nom | Role |
|---|---|
| ReceiveBeginPlay | parent ; si GetWorldState.IsBossDefeated(BossID) -> DestroyActor ; sinon HomeTransform, BossPatterns.Init(Mesh, Patterns), PawnSensing coupe |
| ReceiveDamage | Si rencontre inactive -> StartEncounter(hero) ; parent ; phase 1 et PV/Max <= Phase2Threshold -> Phase 2, SetPhase(2), OnPhaseChanged(2) |
| OnPhaseChanged(NewPhase) | Crochet vide pour les enfants |
| KillMeNow | bIsDead, StopPattern, EndEncounter, MarkBossDefeated(BossID), montage de mort, Delay(duree), parent.KillMeNow (orbe d'Essence, destruction) |
| OnPlayerDied | parent ; StopPattern, EndEncounter, PV au max (SetStatValue), phase 1, retour a HomeTransform |
| StartEncounter(Hero) | Garde ; RegisterTarget + SetFocus(hero) sur l'AIController ; rotation vers le focus a TurnRate (bOrientRotationToMovement false, bUseControllerDesiredRotation true) ; plancher PV si bHeroCannotDie ; cree UI_BossBar (BossActor = self) |
| EndEncounter | Garde ; leve le plancher ; ClearTarget + ClearFocus ; retire la barre |
| SetHeroHealthFloor(bEnable) | HC.AttributeSetRef.SetStatBounds(HealthCurrent, 1 ou 0, HealthMax) |
| GetWorldState | GetComponentByClass(BP_WorldStateComponent) sur le hero |

---

## Intentions et gotchas

- Le boss ne s'active pas a la vue : StartEncounter vient de BP_BossArenaTrigger ou du premier coup recu.
- Patterns est une variable d'acteur passee a Init : les modifications des templates de composants herites via SubobjectDataSubsystem ne s'appliquaient pas au runtime (Patterns vide).
- Reglages propres a un enfant (maillage, table de progression) : toujours via get_object_for_blueprint(data, enfant). get_object() renvoie le template du parent -> le 16/12 tous les ennemis avaient pris le maillage du boss (corrige).
- Rotation : focus IA + RotationRate, pas Motion Warping (les anims ennemies tournent sur le composant SkeletalMesh secondaire : aucun root motion, donc aucun warp). Les reglages sont poses dans StartEncounter car l'AIController force orient-to-movement 540 deg/s a la possession.
- La mort du heros est impossible pendant un combat tutoriel grace au plancher SetStatBounds ; reset complet a la mort pour les autres boss.

## Dependances

- **Utilise** : BP_EnemyPatternComponent, BP_WorldStateComponent (sur HC), BP_AIController_Enemy_Base, BP_AttributeSet_Base.SetStatBounds, UI_BossBar
- **Appele par** : BP_BossArenaTrigger (StartEncounter), BP_NPC_Pretresse (lit bEncounterActive), AN_EnemyEvent (via BPI_EnemyEvents)

## Dettes actives

- Boss tue sans save puis rechargement : reapparait (normal tant qu'il n'y a pas de save auto post-boss)

## Mise a jour 16/12/2026 -- SYS-LoadGame
- ReceiveBeginPlay (branche non vaincu) : s'abonne a BP_SoM_GameMode.OnGameLoaded -> HandleGameLoaded
- HandleGameLoaded : IsBossDefeated(BossID) -> DestroyActor (la save de Reprendre est appliquee apres le BeginPlay du boss)
- Gotcha : une ecriture DSL globale avait supprime la boite de commentaire de KillMeNow, remise

## Mise a jour 16/12/2026 -- MAP-C1Level

- DeathMontage remonte dans BP_Enemy_Base (Boss1 garde AM_Boss1_Death) ; KillMeNow = bIsDead, StopPattern, EndEncounter, MarkBossDefeated, puis parent (qui joue le montage de mort)
- MarkBossDefeated declenche WorldState.OnBossDefeated -> Fountain_C1_Boss1 apparait

## Ajouts 29/12/2026
- StartEncounter : refuse un boss vaincu (chargement dans l arene : borne de PV jamais levee)
- HandleGameLoaded : EndEncounter avant DestroyActor
