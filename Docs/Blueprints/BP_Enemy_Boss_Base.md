# BP_Enemy_Boss_Base -- Snapshot

**Role** : Classe de base des boss : rencontre (debut/fin), phases, patterns via BP_BossPatternComponent, barre de boss, mort jouee jusqu'au bout, reset a la mort du heros, boss vaincu sauvegarde.
**Path UE5** : /Game/Characters/Enemies/Boss/BP_Enemy_Boss_Base
**Parent** : BP_Enemy_Base
**Enfants** : BP_Enemy_Boss1
**Interfaces** : BPI_BossEvents (HandleBossEvent, implemente par l'enfant) + celles de BP_Enemy_Base
**Jalon** : ENEMY-Boss1 (16/12/2026, cree)

---

## Composants et variables (regeneres depuis le graphe)

| Nom | Type | Notes |
|---|---|---|
| BossPatterns | BP_BossPatternComponent | Choix et lecture des patterns |
| BossID | Name | Instance Editable ; cle de DefeatedBossIDs |
| bHeroCannotDie | bool (false) | Plancher de PV du heros a 1 pendant la rencontre (boss tutoriel) |
| Phase2Threshold | float (0.5) | Ratio PV sous lequel on passe en phase 2 |
| DeathMontage | AnimMontage | Joue en entier avant parent.KillMeNow |
| Patterns | Array S_BossPattern | Donnees des patterns, sur le CDO de l'enfant (voir gotchas) |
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
| StartEncounter(Hero) | Garde ; RegisterTarget sur l'AIController ; plancher PV si bHeroCannotDie ; cree UI_BossBar (BossActor = self) |
| EndEncounter | Garde ; leve le plancher ; ClearTarget ; retire la barre |
| SetHeroHealthFloor(bEnable) | HC.AttributeSetRef.SetStatBounds(HealthCurrent, 1 ou 0, HealthMax) |
| GetWorldState | GetComponentByClass(BP_WorldStateComponent) sur le hero |

---

## Intentions et gotchas

- Le boss ne s'active pas a la vue : StartEncounter vient de BP_BossArenaTrigger ou du premier coup recu.
- Patterns est une variable d'acteur passee a Init : les modifications des templates de composants herites via SubobjectDataSubsystem ne s'appliquaient pas au runtime (Patterns vide).
- Reglages propres a un enfant (maillage, table de progression) : toujours via get_object_for_blueprint(data, enfant). get_object() renvoie le template du parent -> le 16/12 tous les ennemis avaient pris le maillage du boss (corrige).
- La mort du heros est impossible pendant un combat tutoriel grace au plancher SetStatBounds ; reset complet a la mort pour les autres boss.

## Dependances

- **Utilise** : BP_BossPatternComponent, BP_WorldStateComponent (sur HC), BP_AIController_Enemy_Base, BP_AttributeSet_Base.SetStatBounds, UI_BossBar
- **Appele par** : BP_BossArenaTrigger (StartEncounter), BP_NPC_Pretresse (lit bEncounterActive), AN_BossEvent (via BPI_BossEvents)

## Dettes actives

- Rotation instantanee vers le heros avant chaque pattern (BTTask_RunBossPattern) -> rotation progressive
- Boss tue sans save puis rechargement : reapparait (normal tant qu'il n'y a pas de save auto post-boss)
