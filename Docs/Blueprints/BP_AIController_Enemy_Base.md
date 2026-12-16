# BP_AIController_Enemy_Base -- Snapshot

**Path UE5 :** `/Game/Characters/Enemies/AI/BP_AIController_Enemy_Base`
**Parent :** AIController
**Dernier snapshot :** 16/12/2026 -- ENEMY-Boss1

---

## Variables (regenerees depuis le graphe)

| Nom | Type | Notes |
|---|---|---|
| CurrentTarget | Actor* | |
| ControlledEnemy | BP_Enemy_Base_C* | |
| HasAggro / TargetActor / HomeLocation | FName | Cles Blackboard (BB_Enemy_Base) |
| AggroRadius / AttackRadius / LoseAggroRadius / LoseAggroDelay | double | |
| LoseAggroTimerHandle | TimerHandle | |
| HomeLoc | Vector | Position de repos |
| TargetNone | Object* | Valeur null BB |
| Blackboard Component / As BP Platforming Character | refs | |

## Fonctions / events

| Nom | Notes |
|---|---|
| OnPossess | Lance le BehaviorTree du pion (BP_Enemy_Base.BehaviorTree) -- 16/12 : avant, BT fixe |
| InitBlackboardKeys(Pawn) | Initialise les cles BB |
| RegisterTarget(Target) | Aggro : TargetActor + HasAggro (appele par PawnSensing ou BP_Enemy_Boss_Base.StartEncounter) |
| ClearTarget / LoseAggro | Fin d'aggro (mort du heros, fin de rencontre boss) |

## Dependances

**Appelle :** BP_Enemy_Base (ControlledEnemy, BehaviorTree)
**Appele par :** BP_Enemy_Base (PawnSensing, OnPlayerDied), BP_Enemy_Boss_Base (StartEncounter / EndEncounter)
**Utilise :** BB_Enemy_Base -- HasAggro, TargetActor, HomeLocation, IsInAttackRange, SelfActor
