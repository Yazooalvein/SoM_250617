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
- DataTable : export_to_json_string / fill_from_json_string perd les TMap a cle enum (ex. FComboStep.NextSteps) -> NE PAS utiliser SetRows (vide NextSteps sur toute la table, 01/01/2027) : unreal.DataTableFunctionLibrary.export_data_table_to_csv_string puis fill_data_table_from_csv_string, verifier NextSteps avant de sauver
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

- Fonction a sorties : chaque branche doit avoir son `return` ; sinon, appelee depuis l'EventGraph, l'appelant garde la valeur de l'appel precedent (degats rejoues, 28/12)

## Gotchas DSL / MCP (19/12/2026, SYS-FixSaveFontaines)
- Une nouvelle `fn` doit d'abord exister : BlueprintToolset.AddFunctionGraph, puis Edit DSL avec params/returns/corps (les parametres se declarent dans le DSL)
- Les Edit/Write DSL font un upsert : une entree absente du texte n'est PAS supprimee ; ecrire `(event X :!delete)`
- Revision : relire le scope juste avant l'Edit ; apres un AddVariable / AddFunctionGraph / Edit d'un autre scope, la session de lecture est perdue (stale-revision / no-read-session)
- Dans un composant, `GetComponentByClass` s'ecrit `Actor.GetComponentByClass` (pas `self.`) ; abonnement a un dispatcher : `(add Classe.Dispatcher cible (delegate NomEvenement))` vers un evenement personnalise
- Un composant porte par un acteur du niveau ne peut pas etre BPI_Saveable (GetComponentsByInterface cherche sur le heros) : son etat vit dans un composant du heros (WorldState)
- Valeur par defaut d'un composant dans un BP : SubobjectDataSubsystem (k2_gather_subobject_data_for_blueprint + SubobjectDataBlueprintFunctionLibrary.get_object) ; execute_python prend un CodeBlock {language, content}
- Edit DSL : apres une compilation, l'Edit renvoie stale-revision ; relire le scope EventGraph complet (la revision renvoyee est la meme, mais la session est rafraichie) puis rejouer l'Edit. Une lecture d'une seule entree ne rafraichit pas le scope EventGraph
- `goto` : si un label est vise par 3 sources (ex. OnCompleted / OnBlendOut / OnInterrupted de PlayMontage), le DSL aplatit le corps du label APRES le noeud (il s'executerait tout de suite) ; faire appeler un evenement personnalise (ex. RollReset) par chaque handler
- K2_SetTimer / K2_ClearTimer : le pin Object reste null en DSL et `(self)` n'est pas une reference ; passer `(GameplayStatics.GetPlayerCharacter 0)` (solo) pour viser le heros
- Montage en Python : modifier un segment ne recalcule pas la duree -> raccourcir la sequence (`controller.resize_number_of_frames`) puis recreer le montage
- SetAnimRootMotionTranslationScale n'est pas expose en Blueprint : pour raccourcir un deplacement a root motion, jouer le montage plus vite puis le couper (StopAnimMontage apres longueur x fraction / play rate)
- DSL (19/12/2026, COMBAT-Block) : cast = `(bind _hero (cast `/Game/Chemin/BP_X` (`self.GetOwner`)))` ; appel / variable d'un autre BP = `/Game/Chemin/BP_X.Membre` + cible en 1er argument ; sorties multiples = `(bind (_a _b) (appel ...))` ; une fonction a plusieurs retours = `(return a b c)` ; ordre des parametres = ordre d'ajout (AddFunctionParam)
- DSL : eviter des `if` successifs avec retour anticipe (cablage douteux) -> une seule condition combinee (and / or / not) + `(else (return ...))`
- Un composant ajoute au heros : SubobjectDataSubsystem (k2_gather_subobject_data_for_blueprint, AddNewSubobjectParams(parent_handle, new_class, blueprint_context), add_new_subobject, rename_subobject) ; les assets modifies par MCP ne sont sur disque qu'apres EditorAssetLibrary.save_asset
- Tag d'acteur sur un BP : get_default_object(bp.generated_class()).tags + compile_blueprint (ex. Unblockable sur BP_SporeCloud)
- UMG (19/12/2026, UI-GameMenu) : un widget `Hidden` / `Collapsed` ne tick plus ; pour garder un Tick actif tout en cachant, RenderOpacity 0 + visibilite HitTestInvisible
- UMG : un slot d'Overlay (et de HorizontalBox) est centre et a la taille du contenu par defaut ; poser horizontal_alignment / vertical_alignment = FILL sur le slot, ET sur le slot de l'enfant dans son parent
- UMG : `ReplaceWidgetWithTemplate` peut laisser un panneau a largeur nulle (enfants non dessines) ; preferer CreateAndAddWidget + MoveWidget des enfants + RemoveWidget de l'ancien. Un delegue ne traverse pas les graphes (lier dans l'EventGraph, evenement personnalise dans le meme graphe)
- MCP : `AddVariable` n'accepte pas `double` (utiliser `float` = double precision) ; `AddFunctionParam` prend (graph, paramName, paramType) -> plutot declarer `(params ...)` dans le DSL ; une Write DSL cible UN scope a la fois (une fonction par appel)
- MCP / PIE : tester un menu = StartPIE, `open L_C1_Zone01` (execute_console_command), InputToolset.InputToolset.ApplyInput ({request:{entries:[{key:{keyName}, value:{x:1,y:0,z:0}}], durationSeconds}}), CaptureEditorImage ; le PIE s'ouvre sur L_MainMenu

## Gotchas (19/12/2026, SYS-Items)
- MCP : des call_tool paralleles sont refuses (editeur occupe) -> enchainer dans un execute_python avec `await call_tool(...)`
- DataTable SetRows : colonnes en camelCase (stackSize) ; reference d'asset = "/Script/Engine.Texture2D'/Game/...'"
- DSL struct utilisateur : `(.StackSize (break /Game/.../FSoM_Item _row))` ; en PIE, spawn = console `summon BP_X_C` (EditorLevelLibrary spawne dans le monde editeur) ; test UI = WidgetFinder.StartService + Query + WidgetExecutor.Click

## Gotchas (19/12/2026, UI-QuickslotAssign)
- UMG / DSL : `(delegate X)` doit etre dans le MEME graphe que l'evenement X -> abonner dans un evenement de l'EventGraph (BindRows), appele depuis la fonction ; `:!signature` ne vise que les dispatchers de la meme classe (sinon evenement personnalise avec les memes params)
- UMG : supprimer un widget dont un evenement est lie -> d'abord `(event `self.X.OnClicked` :!delete)` ; un widget cree par CreateAndAddWidget n'est variable qu'apres ToggleWidgetAsVariable
- Python editeur : paths d'asset en Asset.Asset ; pas de print renvoye (ecrire dans un fichier du scratchpad) ; BlueprintToolset sans add_event_dispatcher (call_tool AddEventDispatcher puis AddFunctionParam sur le graphe `Asset:Dispatcher`) ; get_widgets(...).widgets, widget_name = Name

## Gotchas (20/12/2026, SYS-Shortcuts)
- IA_Interact est Triggered a chaque tick tant que la touche est tenue : toute action de PC.OnInteract / Interact non idempotente doit etre gardee (etat deja fait, delai pour un message ; ex. LastLockedMsgTime) -- sinon les widgets s'empilent
- Niveau neuf (new_level) : vide, GameMode par defaut (DefaultPawn) et aucun eclairage -> poser WorldSettings.default_game_mode = BP_SoM_GameMode, DirectionalLight + SkyLight (Movable, real_time_capture) + SkyAtmosphere
- MCP / PIE : InputToolset.ApplyInput avec `key` (W) ne bouge pas le heros ; utiliser `action` = /Game/Input/InputActions/IA_Move (y = 1 avance) et IA_Interact (x = 1) ; la liste mappedTo d'une touche n'est pas le pawn reel (verifier avec GameplayStatics.get_player_pawn)
- Python editeur : composant d'un BP = SubobjectDataSubsystem ; `k2_find_subobject_data_from_handle(handle)` avant `SubobjectDataBlueprintFunctionLibrary.get_object(data)` ; les noms finissent par _GEN_VARIABLE ; `GameplayStatics.begin_deferred_actor_spawn_from_class` absent -> en PIE `summon BP_X_C` (console) puis set_editor_property + call_method
- Python PIE : widgets = `unreal.WidgetLibrary.get_all_widgets_of_class(world, unreal.UserWidget, False)` (la classe d'un BP n'est pas trouvee par load_blueprint_class) ; evenement d'interface (SaveData) non appelable via call_method avec arguments -> tester la lecture par RefreshFromWorldState sur un acteur re-pose
- DSL : `MoveComponentTo` (latent) : la pin Move / Stop / Return est exec, pas un argument ; un `else` imbrique dans un `elif` est canonise en `elif` : relire le scope apres Edit

## Gotchas (21/12/2026, SYS-EssenceDrop)
- DSL : une ecriture / lecture scopee d'un evenement du EventGraph est refusee si l'evenement partage des noeuds avec un autre ([entry-shares-nodes], ex. OnHeroDied lie par delegate) -> Read / Edit du graphe entier ; Edit exige un Read du MEME scope juste avant, et un Edit en echec invalide la session (relire). Tester la syntaxe risquee dans une fonction jetable du GameMode avant de toucher un gros graphe
- DSL : `set` n'accepte que self.X / local.X / Owner.X (pas une variable `_bind`) ; les locales se declarent `(locals (Nom :type "..."))` et se lisent `(`local.Nom`)` ; ni tableau litteral ni `null` pour un tableau (passer une locale) ; sorties multiples `(bind (_outhit _returnvalue) ...)` dans l'ordre des pins ; `(return X)` dans les branches if / else ; LineTraceSingle : canal "TraceTypeQuery1" = Visibility, "Visibility" est refuse
- Une fonction declaree avec `(params ...)` dans une Write DSL exige que le graphe existe deja (AddFunctionGraph d'abord) ; la Write cree ensuite les params et les retours
- Python PIE : `hero.call_method('ReceiveDamage', (dmg, pc, pc))` tue le heros par le vrai chemin (BPI_TakeDamage ; Instigator ne doit pas etre None) ; `ws.call_method('SaveData', (sg,))` marche avec un SaveGame de `create_save_game_object` ; ne pas lancer ApplyInput pendant un execute_python long (mesure faussee)
- Test avec fontaine : GameMode.ActivateFountain et les AutoSave ecrivent Saved/SaveGames/Slot_1.sav -> copier le .sav AVANT (scratchpad), le restaurer APRES, verifier par sha256sum
- L'origine d'un acteur fontaine est au sol : y poser un personnage l'enfonce (capsule) et le bloque -> ajouter la demi-hauteur de capsule (+ 5)

## Gotchas (21/12/2026, MAP-MeshTerrainTest)
- Python editeur : `Vector3d` et `HitResult` sont opaques -> lire / ecrire les proprietes par `EditorToolset.ObjectToolset.GetProperties / SetProperties` (JSON, champs en camelCase, `ChannelName` = {"name": ...}) ; `HitResult.to_tuple()` : [0] = touche, [5] = impact_point
- Ajouter un composant a un acteur : `unreal.ActorToolset.add_component(owner, classe, nom)` ; un parametre de toolset mal nomme est refuse sans effet (le message donne les noms valides)
- Une sauvegarde (niveau, assets) lance une Â« slow task Â» qui bloque les appels MCP jusqu'a sa fin
- PCG (Spatial Noise, Difference, Mesh Partition Query) : voir Docs/Architecture/MeshTerrain_PCG.md

## Gotchas (21/12/2026, MAP-VillageExit-Habillage)
- Python : `unreal.Rotator(a, b, c)` = (roll, pitch, yaw), pas (pitch, yaw, roll) : `Rotator(0, yaw, 0)` couche l'acteur ; creer `Rotator()` puis affecter `.roll / .pitch / .yaw`
- `execute_python` renvoie la derniere expression du script ; `print` va au log (LogPython), pas au resultat
- Une `MaterialInstanceConstant` n'a pas `get_bounding_box` : filtrer les assets par prefixe `SM_` avant de charger un mesh
- Barrieres invisibles visibles dans l'editeur : `actor.set_is_temporarily_hidden_in_editor(True)` pour une capture (non sauvegarde)
- Capture : `SceneCaptureToolset.CaptureEditorViewport` apres `EditorAppToolset.SetCameraTransform` (parametres `translation` / `rotation`) ; le fichier image est sous `.claude/projects/.../tool-results` (tiret dans le nom du dossier, pas de souligne)
- **Python editeur / navigation (21/12/2026)** : NavMeshBoundsVolume neuf = rien de construit sans console RebuildNavigation ; NavModifierVolume se pose par EditorActorSubsystem.spawn_actor_from_class (EditorLevelLibrary renvoie None) ; PCGComponent.dirty_generated / regenerate_in_editor sont des booleens, pas des fonctions ; pour changer la collision d'un spawner PCG : modifier le descripteur dans mesh_entries, puis cleanup_local(True) et PCGEditorSubsystem.ExecuteGraphInstance ; ne pas assigner mesh_selector_parameters (lecture seule, l'objet est modifie en place).

## Gotchas (22/12/2026, sauvegarde / widgets)
- PIE lance directement sur une carte : la save n'est pas chargee (GameMode.BeginPlay ne charge que si LaunchIntent = Reprendre) ; AutoSave ne fait rien sans CurrentSaveGame
- Un widget cree par CreateAndAddWidget (ex. TextBlock) n'est pas une variable : ToggleWidgetAsVariable puis compiler avant d'ecrire le DSL
- Test PIE auto : verifier la carte ouverte dans l'editeur avant StartPIE (le menu principal peut l'etre) et copier Saved/SaveGames avant, restaurer apres

- DSL : sur une autre cible, `SceneComponent.SetVisibility` demande les 3 arguments (cible, valeur, propagate), sinon la cible est prise pour la valeur
- Mesh TRELLIS noir apres bake : verifier la carte de normales (part de texels bleu < 128) ; EEVEE / UE, pas le rendu de la chaine
- `run_prompt.py` controle la VRAM avec `ollama ps` : Ollama ferme + sortie capturee = blocage ; lancer l'application Ollama avant
- Python UMG : get_editor_property d'une struct (font...) renvoie une reference ; la modifier sur un widget "modele" modifie cet asset -> ne modifier que la struct du widget cible, puis verifier get_dirty_content_packages

## Gotchas (23/12/2026, FORGE-Draft)
- DSL Write / Edit sur un SpawnActorFromClass dont la source de Class change : pins exposes perdus (echec, rien d'ecrit) -> recabler noeud par noeud (BlueprintToolset CreateNode / ConnectPins / DeleteNode)
- execute_python + call_tool : resultat renvoye sans enveloppe returnValue ; la valeur retournee est la derniere expression (print va au log)
- CreateNode : lecture de variable = "Chemin/BP.Variable" (pas "get ...")
- BP duplique : reecrire un event d'interface existant echoue (nom en double) -> supprimer les noeuds d'abord

## Gotchas (23/12/2026, SYS-TalentTree)
- Ajouter un membre a une structure utilisee par des DataTables peut VIDER leurs colonnes Map (FComboStep.NextSteps) : exporter les tables avant, comparer apres (git permet aussi de relire l'original)
- Une ligne NextSteps vers un coup filtre par LevelMin doit etre testee (Map_Contains dans HandleAttack), sinon le heros reste bloque

## Gotchas (24/12/2026, SYS-Consumables)
- MCP : les appels unreal59 partent en tache de fond -> grouper lectures et ecritures dans un execute_python (call_tool) ; get_symbol prend `name`
- Test PIE de sauvegarde : GameMode.CurrentSaveGame n'est pas modifiable sur l'instance -> `gm.call_method('LoadGame')` (copier puis restaurer Saved/SaveGames)

## Gotchas (24/12/2026, ENEMY-MiniBoss)
- Ennemis : GravityScale 2.5 et BrakingDecelerationFalling herites -> un LaunchCharacter calcule avec 980 retombe trop court ; utiliser MovementComponent.GetGravityZ et mettre le freinage en l'air a 0
- PIE lance sur la carte : un AutoSave (mort d'un boss) peut ecrire Slot_1.sav -> copier avant tout test, restaurer apres
- Test d'attaque forcee : arreter le BT (brain_component.stop_logic), ne pas deposseder l'ennemi (le mouvement s'arrete)
- execute_python : {script: {language: "Python", content}} ; la valeur renvoyee est la derniere expression

## Gotchas (25/12/2026, SYS-ShortcutLift)
- Python sur un acteur de niveau : chaque set_editor_property sur un composant relance la construction -> reprendre le composant (get_editor_property) avant l'ecriture suivante
- Surcharger une fonction d'interface du parent : AddFunctionGraph(nom) puis BlueprintDsl Write
- Test d'un MoveComponentTo en PIE par script : attendre la fin sur la variable d'etat, pas sur une duree (le temps de jeu retarde sur le temps reel)

## Gotchas (25/12/2026, ENEMY-Mountain / L_C2_Region)
- BP duplique : ecrire `self.HandleBossEvent` dans le DSL (le chemin complet de l'interface est ambigu) ; RemoveFunctionGraph apres avoir reecrit les appelants
- DSL : arguments positionnels parfois mal lies (K2_AddActorWorldOffset, Montage_Play) -> mots-cles
- Carte generee par script : recharger, RebuildNavigation, ATTENDRE et verifier un chemin avant d'enregistrer
- Pan incline contre palier rond : ajouter un raccord plat, sinon deux trous ; verifier le sol sur toute la largeur
- **Navigation apres load_level par script (25/12/2026)** : RebuildNavigation refuse avec "build is locked (flags: 0x20)" (AsyncLoadLock). Sequence qui marche, en appels MCP separes avec attente : load_level, puis AutomationLibrary.finish_loading_before_screenshot(), puis ~100 s, puis RebuildNavigation, verifier un chemin, enregistrer
- **Filtre par dossier + boite englobante (25/12/2026)** : avant de detruire des acteurs, exclure le tag PlaineDecor (la montagne a une boite immense et passait le filtre)
- RebuildNavigation par script : apres CHAQUE rebuild, lire Saved/Logs pour "navigation build is locked" ; refuse, l'ancien navmesh reste et fausse les tests de chemin (25/12/2026). Attendre ~200 s + finish_loading + ~150 s.
- Plateforme mobile qui porte le heros (MoveComponentTo) : l'acteur DOIT tiquer (Event Tick), sinon le heros a une image de retard (25/12/2026).

- BlueprintEditorLibrary.add_event_override n'est PAS idempotent : un 2e appel cree un 2e noeud et casse la compilation. compile_blueprint (Python) ne leve pas d'erreur : compiler avec BlueprintToolset.CompileBlueprint, qui les renvoie (25/12/2026).

## Gotchas (26/12/2026, generation de cartes en Python)
- Une carte deja chargee dans la session ne peut pas etre recreee sous le meme nom (meme apres delete_asset) : prendre un nom neuf ; new_blank_map(False) avant de recharger
- Apres duplicate_asset : save_asset avant load_level ; apres destroy_actor, ne pas reutiliser l'ancienne liste d'acteurs
- Extraire un bloc d'un autre script : verifier qu'il ne contient pas aussi des appels (mobs dupliques)

## DSL / Python (ENEMY-Acte1, 26/12/2026)
- Write sur un evenement d'interface existant cree un doublon -> Read puis Edit
- Fonction de composant : passer les broches par nom (:`self`, ...) ; broche Expose on Spawn de SpawnActor : par nom
- Fonction a broches d'execution (DoesDataTableRowExist) liee avant un while = evaluee une seule fois

## Gotchas (27/12/2026, COMBAT-HitFeel)
- BP_Weapon_Base envoie un **Controller** en Instigator de ReceiveDamage : passer par son Pawn avant tout usage comme acteur. Un test qui passe le heros directement ne le voit pas : tester avec une vraie attaque (InputToolset, durationSeconds 0.1 ; 0 ne lance pas l'attaque)
- AND Blueprint sans court-circuit : `and (IsValid x) (x.Fonction)` leve Accessed None -> deux Branch imbriques
- Noeud latent (PlayDynamicForceFeedback, Delay) interdit dans une fonction -> custom event

- Niagara via MCP : AddUserVariables prend `variablesToAdd` ; un input masque par un switch est refuse (DirectionalBurst : Sprite Size Min / Max en Vector2f) ; lien a un parametre = HLSL `User.X` ; anneau = ShapeLocation "Ring / Disc" + Disc Coverage
- PIE : un NiagaraComponent termine reste visible par ObjectIterator (faux positifs) ; un test qui tue un boss autosauve : sauvegarder / restaurer Slot_1.sav entre deux essais

- DSL Read renomme les variables liees (`_hero` -> `_asbp_so_m_hero_character`) : reecrire la fonction entiere plutot que d'ajouter des lignes avec l'ancien nom
- Sorts en PIE : Lumina verrouillee dans certaines sauvegardes -> appeler UnlockDeity('Lumina') avant de tester

## Gotchas (28/12/2026, Corruption + nacelle)
- Un composant enfant d'un composant qui bouge bouge avec : verifier la hierarchie (SubobjectDataSubsystem) avant de placer un volume fixe au construction script
- Heros transporte a grande vitesse : tout collisionneur sur la trajectoire l'arrache (murs invisibles compris) -> IgnoreActorWhenMoving le temps du trajet ; balayer la trajectoire par box trace
- DSL : SetMovementMode, SetOverlayMaterial = broches nommees ; type vecteur de parametre = "Vector Structure" ; Read ne prend pas un evenement comme scope (lire EventGraph)

## 28/12/2026
- DSL : type de parametre "Boolean" (pas "bool") ; position d'un acteur = K2_GetActorLocation
- MCP : AddVariable prend typeName, AddObjectVariable prend variableName + objectClass
- BP_SaveGame_SoM : variables non modifiables depuis Python (non Instance Editable) ; les rendre editables, ecrire le slot, puis reload_packages sans enregistrer

- IA_Interact se repete tant que la touche est tenue : toute ouverture de menu depuis Interact doit verifier que le widget n'est pas deja affiche
- Python : get_all_widgets_of_class avec top_level_only=False compte aussi les widgets fermes non detruits
- Retargeting : un os racine a l'echelle 100 reduit les anims au 1/100 -> reexporter le mesh en cm
- GetAllActorsOfClass avec un chemin de classe faux : compile quand meme, classe nulle
- Supprimer puis recreer un asset reference par un noeud vide la reference : vider l'asset au lieu de le supprimer (cine_*.py)
- Acteur de niveau : reference interdite vers un acteur d'un autre sous-niveau (la carte ne s'enregistre plus)
- Lumieres : "unitless" 625 = 1 candela ; avec l'exposition du projet, compter en milliers de candelas
- DSL : comparer un enum par sa valeur numerique, verifier l'ordre en PIE (EAttackInputType : leger = 1)

## Gotchas (02/01/2027, ANIM-Pass1-Hero)
- Attaque sans root motion = le heros peut marcher pendant le coup -> HC.Move filtre sur CurrentAttackMontage
- ABP_Hero : Y des blends = vitesse / Max Ground Speed (750) -> mettre les echantillons de course a la vitesse reelle, sinon melange marche / course
- Ne pas tester une copie d'ABP_Hero en changeant l'anim class : HC caste en ABP_Hero pour donner WeaponType (a renseigner a la main)
- DSL AnimGraph : BlendListByEnum impossible a recreer (enum inconnu) -> BlendListByInt + Conv_ByteToInt
