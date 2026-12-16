# BP_BossPatternComponent -- Snapshot

**Role** : Choisit et joue les patterns d'un boss (portee, phase, cooldown, poids), signale leur fin. Generique : aucun code propre a un boss.
**Path UE5** : /Game/Characters/Enemies/Boss/BP_BossPatternComponent
**Type** : ActorComponent
**Jalon** : ENEMY-Boss1 (16/12/2026, cree)

---

## Variables (regenerees depuis le graphe)

| Nom | Notes |
|---|---|
| Patterns | Array S_BossPattern (PatternName, RangeMin, RangeMax, Cooldown, Weight, MinPhase, PlayRate, Montage) -- recu par Init |
| CooldownEnds | Map Name -> Float (temps de fin de cooldown) |
| CurrentPhase (1) / Phase2PlayRateMul (1.2) / Phase2CooldownMul (0.7) | Phase 2 : patterns plus rapides, cooldowns plus courts |
| bIsRunning / CurrentPatternName / TargetMesh | Etat du pattern en cours |
| OnPatternEnded(PatternName) | Dispatcher |

## Fonctions

| Nom | Role |
|---|---|
| Init(Mesh, InPatterns) | Mesh cible, patterns, phase 1, cooldowns vides |
| SetPhase(NewPhase) | |
| SelectPattern(Distance) -> Index | Filtre portee/phase/cooldown, tirage pondere, -1 si aucun |
| RunPattern(Index) -> Started | Montage_Play (rate x1.2 en phase 2), cooldown, timer FinishPattern a duree/rate |
| FinishPattern | bIsRunning false + OnPatternEnded |
| StopPattern | Si bIsRunning : ClearTimer, Montage_Stop 0.2 (sans OnPatternEnded) |

## IA associee

- **BTTask_RunBossPattern** (/Game/Characters/Enemies/Boss/AI/) : TargetKey ; SelectPattern(distance) ; echec si la cible est a plus de MaxFacingAngle (25 deg, editable) de la face du boss -> le BT passe au MoveTo pendant que le boss pivote (focus IA) ; SetAttackTurning(true) pendant le pattern, false a la fin / abort ; bind OnPatternEnded -> FinishExecute(true) ; abort -> StopPattern + FinishAbort
- **BT_Boss1** (BB_Enemy_Base) : Selector [ Sequence(HasAggro, abort both) -> Selector [ RunBossPattern -> Wait 0.6 | MoveTo TargetActor r250 ] | Wait 1 ]
- **AN_BossEvent** (AnimNotify, EventName) -> BPI_BossEvents.HandleBossEvent sur le proprietaire du mesh

## Gotchas

- Garde bIsRunning dans StopPattern : a la mort, EndEncounter -> ClearTarget fait aborter la tache BT au tick suivant ; sans garde, le Montage_Stop coupait le montage de mort (bug corrige 16/12).
- Le temps de fin est un timer (duree / rate) et non OnMontageEnded : plus simple en DSL, suffisant tant que les montages ne sont pas interrompus par un hit.

## Dettes actives

- Aucune
