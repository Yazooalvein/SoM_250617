# Regles Blueprint, DSL et gotchas -- Shadow of Mana

Sorties de CLAUDE.md le 19/12/2026 (economie de tokens). A lire avant toute edition de Blueprint. Detail par systeme : Systemes_Reference.md.

## Conventions architecture (IMPERATIVES)
- `SetStatValue(StatName, Value)` = UNIQUE point de modification des stats
- `GetStatValue(StatName)` = UNIQUE point de lecture des stats (Option B)
- `OnStatChanged` = dispatcher de notification
- `BP_SoM_GameMode` : Player Controller Class = BP_SoM_PlayerController
- Hit Flash ennemi : ABANDONNE
- Inputs : source unique Content/Input/InputActions/

---


## Regles transverses

- SetStatValue = UNIQUE point de modification des stats ; GetStatValue(Name) -> double (Pure) = UNIQUE point de lecture
- Natives AttributeSet : HealthMax/StaminaMax/ManaMax UNIQUEMENT ; *Current vivent dans StatValues
- GOTCHA CRITIQUE : guard HealthMax dans SetStatValue = SET natif direct, jamais FMin(Value, HealthCurrent) (-> HealthMax = 0)
- Composants : NE PAS stocker AttributeSetRef en variable -- GetOwner -> Cast dynamiquement
- Lock-On : GetComponentByClass(BP_CombatLockOnComponent) sur GetPlayerCharacter(0), PAS GetPlayerController(0)
- Ennemis : BP_AIController_Enemy_Base.OnPossess force bOrientRotationToMovement + RotationRate 540 -> tout reglage de rotation d'un ennemi se fait apres la possession (ex. Boss.StartEncounter)
- Python : unreal.Rotator(roll, pitch, yaw) en positionnel -> toujours nommer les arguments
- DataTable : export_to_json_string / fill_from_json_string perd les TMap a cle enum (ex. FComboStep.NextSteps) -> modifier des lignes avec EditorToolset.DataTableToolset.SetRows
- Combo : InitComboTree ne garde que les lignes dont WeaponID = arme courante -> une nouvelle arme a besoin de sa table DT_Combo_* (ou de lignes a son ID)
- Composant herite regle pour un enfant : get_object_for_blueprint(data, enfant), jamais get_object (ecrit le template du parent -> tous les enfants changent)
- DSL : Write efface les boites de commentaire des entrees non reecrites du graphe -> modification ciblee = Read + Edit (scope graphe)
- Expose on Spawn : un SpawnActor avec une classe de base passe la valeur de la BASE pour chaque variable exposee (ecrase l'enfant) -> n'exposer que ce que le spawner fournit
- Save : LoadData REMPLACE l'etat (SET / Clear), jamais d'ajout ; un acteur du niveau qui lit la save a son BeginPlay s'abonne aussi a GameMode.OnGameLoaded
- DSL : sur HeroCharacter, Edit avec scope "EventGraph" ; une instruction ecrite apres des blocs de pins (:`Completed` ...) n'a pas de cablage fiable -> la mettre dans chaque bloc (bug du saut 15/12)
- DSL : appel sur une autre cible = autant d'arguments que d'entrees non-self -> self implicite ; passer toutes les entrees (ex. bTeleport) ; sorties multiples = (.OutHit _x) / (.ReturnValue _x) ; surcharge d'un event custom du parent = (event `self.KillMeNow` ...)
- Interfaces : RenameGraph d'une fonction d'interface laisse les evenements des implementeurs orphelins (Missing Event)
- DSL : (range stop) est EXCLUSIF -> (range (Array_Length X)) parcourt tout le tableau ; (range (- Length 1)) saute le dernier element (bug des Eclats 17/12)
- Lecture Blueprint : BlueprintDslToolset.Read (assetPath, scope = graphe/fonction) ; AnimGraph : AnimBlueprintDslToolset, essai sur copie d'abord
- Git : si conflit LFS -> git checkout origin/main -- Docs/ + commit + push --force-with-lease
