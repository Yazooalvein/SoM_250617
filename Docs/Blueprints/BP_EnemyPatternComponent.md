# BP_EnemyPatternComponent -- Snapshot

**Role** : Choisit et joue les attaques (patterns) d'un ennemi, boss ou mob, selon la portee, la phase, le cooldown et le poids, puis signale leur fin. Generique : aucun code propre a un ennemi.
**Path UE5** : /Game/Characters/Enemies/Patterns/BP_EnemyPatternComponent (ex-/Boss/BP_BossPatternComponent)
**Type** : ActorComponent
**Jalon** : ENEMY-Boss1 (16/12/2026, cree) ; QA-DettesC1 (17/12/2026, boucle SelectPattern) ; ENEMY-Types (17/12/2026, renomme et generalise aux mobs, SetAttackTurning)

---

## Variables (regenerees depuis le graphe)

| Nom | Notes |
|---|---|
| Patterns | Array S_EnemyPattern (PatternName, RangeMin, RangeMax, Cooldown, Weight, MinPhase, PlayRate, Montage), recu par Init |
| CooldownEnds | Map Name -> Float (temps de fin de cooldown) |
| CurrentPhase (1) / Phase2PlayRateMul (1.2) / Phase2CooldownMul (0.7) | Phase 2 : patterns plus rapides, cooldowns plus courts |
| bIsRunning / CurrentPatternName / TargetMesh | Etat du pattern en cours |
| AttackTurnRate (-1) | Rotation du porteur (deg/s) pendant une attaque ; -1 = inchangee (mobs) ; 25 sur le composant BossPatterns de BP_Enemy_Boss_Base |
| SavedRotationRate | RotationRate du porteur avant l'attaque, restauree a la fin |
| OnPatternEnded(PatternName) | Dispatcher |

## Fonctions

| Nom | Role |
|---|---|
| Init(Mesh, InPatterns) | Mesh cible, patterns, phase 1, cooldowns vides |
| SetPhase(NewPhase) | |
| SelectPattern(Distance) -> Index | Filtre portee/phase/cooldown sur tous les patterns, tirage pondere, -1 si aucun |
| RunPattern(Index) -> Started | Montage_Play (rate x1.2 en phase 2), cooldown, timer FinishPattern a duree/rate |
| FinishPattern | bIsRunning false + OnPatternEnded |
| StopPattern | Si bIsRunning : ClearTimer, Montage_Stop 0.2 (sans OnPatternEnded) |
| SetAttackTurning(bAttacking) | Si AttackTurnRate >= 0 : sauve puis remplace la RotationRate du porteur (cast Character seulement), la restaure a la fin |

## Utilisateurs

| Porteur | Composant | Patterns (CDO) | BT |
|---|---|---|---|
| BP_Enemy_Boss_Base / Boss1 | BossPatterns (AttackTurnRate 25) | Fauche, Bond, Eclats | BT_Boss1 |
| BP_Enemy_Sporgnon | EnemyPatterns | Coup de tete 0-170 (cd 1.2), Spores 230-600 (cd 6) | BT_Enemy_Patterns |
| BP_Enemy_Dardelle | EnemyPatterns | Piqure 0-200 (cd 1.4), Dard 250-1000 (cd 5) | BT_Enemy_Patterns |

Le porteur appelle `Init(SkeletalMesh, Patterns)` dans son BeginPlay (apres `parent.ReceiveBeginPlay`) et implemente BPI_EnemyEvents.

## IA associee

- **BTTask_RunEnemyPattern** (/Game/Characters/Enemies/AI/) : TargetKey ; pose le focus IA sur la cible (K2_SetFocus) ; SelectPattern(distance) ; echec si la cible est a plus de MaxFacingAngle de la face du porteur (25 deg sur BT_Boss1, 60 sur BT_Enemy_Patterns), le BT passe alors au MoveTo ; PatternComp.SetAttackTurning(true) pendant le pattern, false a la fin ou a l'abort ; OnPatternEnded -> FinishExecute(true). Plus aucun cast vers un type d'ennemi.
- **BT_Boss1** (BB_Enemy_Base) : Selector [ Sequence(HasAggro) -> Selector [ RunEnemyPattern -> Wait 0.6 | MoveTo TargetActor r250 ] | Wait 1 ]
- **BT_Enemy_Patterns** (BB_Enemy_Base, copie de BT_Boss1) : Selector [ Sequence(HasAggro, service BTService_CheckAggroDistance) -> Selector [ RunEnemyPattern (face 60) -> Wait 0.5 | MoveTo TargetActor r100 (TimeLimit 0.8, ForceSuccess) ] | MoveTo HomeLocation r60 | Wait 1 ]
- **AN_EnemyEvent** (/Game/Characters/Enemies/Animations/, EventName) -> BPI_EnemyEvents.HandleBossEvent sur le proprietaire du mesh
- **BPI_EnemyEvents** (/Game/Characters/Enemies/Patterns/) : HandleBossEvent(EventName). La fonction garde son ancien nom (voir dettes).

## Gotchas

- Garde bIsRunning dans StopPattern : a la mort, EndEncounter -> ClearTarget fait aborter la tache BT au tick suivant ; sans garde, le Montage_Stop coupait le montage de mort (bug corrige 16/12).
- Bug corrige 17/12 (QA-DettesC1) : la boucle de SelectPattern s'arretait a Length - 2 (range exclusif du DSL), donc le dernier pattern n'etait jamais candidat.
- Le temps de fin est un timer (duree / rate) et non OnMontageEnded : suffisant tant que les montages ne sont pas interrompus par un hit.
- Le MoveTo de BT_Enemy_Patterns est borne a 0.8 s : le mob se rapproche par pas et reteste ses patterns, donc l'attaque a distance a sa chance avant le corps a corps.
- Un mob en bOrientRotationToMovement (Sporgnon) ignore le focus et pivote en marchant ; Dardelle passe en rotation par controleur (BeginPlay) et suit le focus.

## Dettes actives

- Renommer HandleBossEvent -> HandleEnemyEvent : RenameGraph sur l'interface laisse l'evenement de Boss1 orphelin (Missing Event) ; a refaire en recreant les evenements des 3 implementeurs
- Le focus IA reste sur le heros quand l'aggro est perdue (retour au point d'apparition en regardant le heros pour Dardelle) -> ClearFocus dans BTService_CheckAggroDistance
