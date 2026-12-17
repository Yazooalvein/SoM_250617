# CLAUDE.md -- Shadow of Mana / Contexte IA

Ce fichier est lu par Claude au debut de chaque session pour retrouver le contexte du projet rapidement.
Il est lu par Claude.ai (via GitHub MCP) et par Claude Code (repo local + MCP officiel UE5.9).

---

## Projet

- **Nom** : Shadow of Mana (SoM)
- **Genre** : ARPG Blueprint Only, inspire Secret of Mana + Dark Souls
- **Developpeur** : Nico (GitHub : Yazooalvein)
- **Repo** : https://github.com/Yazooalvein/SoM_250617
- **Moteur** : Unreal Engine 5.9 (migre depuis 5.7.4 le 15/12/2026 ; sauvegarde 5.7 : D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15)

---

## Setup technique actuel Claude <> Projet

- **MCP officiel UE5.9** (depuis 15/12/2026) : serveur `unreal59` de Claude Code, http://127.0.0.1:8000/mcp, actif quand l'editeur est ouvert ; Python editeur active (PythonScriptPlugin)
- **UnrealClaude** : RETIRE le 15/12/2026 (plugin, scripts, workflow agent) -- remplace par le MCP officiel UE5.9 ; ancien journal : Docs/Archives/Session_UnrealClaude.md
- **GitHub MCP** : node.exe --use-system-ca + NODE_TLS_REJECT_UNAUTHORIZED=0
- **Claude** : plan Pro, memoire activee
- **Claude Code** (depuis 14/12/2026) : pilote seul le pipeline art 3D -- Blender 5.3.1 sans fenetre via blender-agent-skills 2.0.0, ComfyUI portable + TRELLIS.2 dans C:\AI\ComfyUI\. Voir Docs/Architecture/ART_Pipeline.md + ART_Pipeline_Session.md (suivi tenu par Claude Code)

---

## Convention de nommage des jalons

```
Cycles = milestones jouables (C1, C2, C3, C4)
Jalons = prefixe thematique + nom court

Prefixes :
  COMBAT-   : mecaniques de combat (armes, lock-on, combo, inputs, camera)
  MAGIC-    : systeme magie (sorts, deites, radial magie, arbre talents)
  SYS-      : systemes transversaux (save, corruption, essence, statuseffects)
  ENEMY-    : ennemis (base, types, boss, IA)
  MAP-      : niveaux et zones
  HUD-      : interface joueur
  ANIM-     : animations
  DESIGN-   : sessions de design pur (pas de code)
  ART-      : sessions art (modeles, textures)
  MUS-      : sessions musique
  SESSION-  : sessions de design narratif/lore
  NAR-      : systemes narratifs (dialogue, quete, compagnons)
  FORGE-    : systeme de forge et equipement
  AUDIO-    : son et musique en jeu
  UI-       : menus et interfaces hors HUD
  QA-       : tests et qualite
  BUILD-    : builds distribuables
```

---

## Workflow Claude

### Roles
**Claude.ai** : chef de projet, planification, decisions archi, revues, mise a jour docs via GitHub MCP
**Claude Code** : repo local + MCP officiel UE5.9 -- lit, modifie, compile et teste les Blueprints ; pipeline art 3D ; docs et commits

### Regles de modification Blueprint (depuis 15/12/2026) -- Claude modifie, Nico valide
1. Lire avant d'ecrire : le graphe reel (BlueprintDslToolset.Read) fait foi, pas la fiche Docs/Blueprints/
2. Presenter le changement (DSL ou description nœud par nœud) AVANT de l'appliquer
3. Edit cible de preference a Write ; rester dans le perimetre du jalon
4. Apres modification : CompileBlueprint, puis test PIE + lecture des logs quand le comportement change
5. Nico valide en jeu ; commit seulement apres son accord explicite
6. AnimBlueprints : tester d'abord sur une copie de l'asset avant de toucher l'original
7. Le MCP n'est joignable que si l'editeur UE5.9 est ouvert sur le projet

---

## Documentation du projet -- structure et maintenance

### Fichiers a lire en debut de session
- `CLAUDE.md` (ce fichier)
- `Docs/Journal_Modifications.md`

### Fichiers a maintenir apres chaque session

| Fichier | Quand le mettre a jour |
|---|---|
| `CLAUDE.md` | A chaque session |
| `Docs/Journal_Modifications.md` | A chaque session |
| `Docs/Roadmap_Gameplay.md` | Quand un jalon change |
| `Docs/Architecture/Decisions.md` | A chaque decision importante |
| `Docs/Architecture/Stats_Progression.md` | Quand les stats changent |
| `Docs/Architecture/Combat_StatusEffects.md` | Quand effets statut ou Corruption changent |
| `Docs/Architecture/Economy_Drops.md` | Quand economie ou drops changent |
| `Docs/Architecture/Weapons_Progression.md` | Quand progression armes change |
| `Docs/Architecture/SaveSystem.md` | Quand le systeme de save evolue |
| `Docs/Architecture/Input_Architecture.md` | Quand les inputs changent |
| `Docs/Architecture/RadialMenu_Architecture.md` | Quand le radial evolue |
| `Docs/Lore_ShadowOfMana.md` | Quand le lore ou le cast change |
| `Docs/Project_Architecture_Index.md` | Quand un nouveau fichier doc est cree |
| `Docs/Blueprints/INDEX.md` | Quand un snapshot BP est cree ou mis a jour |
| `Docs/Blueprints/[BP].md` | Apres chaque jalon modifiant ce Blueprint |

---

## Blueprint Snapshot Layer -- PROTOCOLE PERMANENT

### Pourquoi
Le MCP UE5.9 ne donne acces aux graphes que quand l'editeur est ouvert, et les sessions claude.ai ne voient que GitHub.
Les fiches gardent ce que le graphe ne dit pas (role, dependances, intentions, gotchas, dettes) et un resume
des variables/fonctions, regenere depuis le graphe reel.

### Structure
Docs/Blueprints/[BP].md, Docs/DataTables/[DT].md, Docs/Structs/[S].md -- liste a jour dans Docs/Blueprints/INDEX.md

### Format d'un fichier snapshot (allege depuis 15/12/2026)
Chaque fichier `Docs/Blueprints/[BP].md` contient :
- Role, Path UE5
- Variables et fonctions : liste regeneree depuis le graphe (ListVariables / ListFunctions / DSL Read), sans detail nœud par nœud
- Intentions de conception et gotchas (ce que le graphe ne montre pas)
- Dependances : qui appelle ce BP, qui il appelle
- Dettes actives liees a ce BP
- Date et jalon du dernier snapshot

### Quand mettre a jour
- **Fin de chaque jalon** qui modifie un BP -> mettre a jour le fichier snapshot correspondant
- **Pas a chaque commit** -- granularite = jalon
- **Nouveau BP cree** -> creer son snapshot avant la fin de la session
- **INDEX.md** -> mis a jour en meme temps que chaque snapshot

### Qui fait quoi
- **Claude Code** : regenere les fiches depuis le graphe reel via MCP en fin de jalon et committe
- **Claude.ai** : lit les fiches (pas d'acces a l'editeur)
- **Nico** : ne touche pas a ces fichiers manuellement

### Regle de lecture en debut de jalon
Avant de concevoir quoi que ce soit sur un BP, lire sa fiche dans `Docs/Blueprints/`.
Si l'editeur UE5.9 est ouvert, relire aussi le graphe reel (il fait foi) ; si fiche et graphe divergent, regenerer la fiche.

### Commit message pour les snapshots
```
doc: Blueprints/[BP].md - snapshot [NomJalon]
```

---

## Conventions Blueprint

### Conventions architecture (IMPERATIVES)
- `SetStatValue(StatName, Value)` = UNIQUE point de modification des stats
- `GetStatValue(StatName)` = UNIQUE point de lecture des stats (Option B)
- `OnStatChanged` = dispatcher de notification
- `BP_SoM_GameMode` : Player Controller Class = BP_SoM_PlayerController
- Hit Flash ennemi : ABANDONNE
- Inputs : source unique Content/Input/InputActions/

---

## Architecture cle -- carte (detail : Docs/Architecture/Systemes_Reference.md)

- **HC** `BP_SoM_HeroCharacter` = coordinateur leger, pas d'etat metier ; composants : CombatLockOn (lock-on), Magic (magie), ComboManager (arme courante = source unique CurrentWeaponID, combo), Inventory (armes decouvertes), Corruption (deites, purge, faiblesse 75)
- **Stats** : BP_AttributeSet_Base (TMap StatValues/Min/Max, lignes de DT_StatList dont Attaque et ChanceCritique) -- voir regles transverses ci-dessous ; Stats_Progression.md
- **Degats hero** : BP_Weapon_Base.TryDealDamage = Attaque x WeaponCoeff (DT_Weapons) x crit (ChanceCritique + ChanceCrit arme, plafond 75 %, x(1+DamageCrit/100)) x bonus coup parfait ; une touche par cible et par coup (TouchedActors)
- **Essence** : BP_EssenceDrop = drop passif au sol, MORT HERO ; BP_EssenceOrb = drop actif qui vole, MORT ENNEMI -- ne pas confondre
- **Interfaces** : BPI_Lockable (ciblage), BPI_Saveable (save, SaveSystem.md), BPI_Interactable (PC.OnInteract, jamais de cast sur type concret)
- **Save / chargement** : GameMode = HasSave / LoadGame / DeleteSave / ApplyLoadedSave (seul chemin, lancement + mort, LoadData REMPLACE l'etat) + dispatcher OnGameLoaded ; ecriture = ActivateFountain (1re activation) / OnFountainRest (repos) ; dispatcher OnWorldReset (repos, mort, Reprendre) ; page d'accueil L_MainMenu (BP_SoM_GameMode_Menu, UI_MainMenu, UI_ConfirmDialog) ; BP_SoM_GameInstance.LaunchIntent traverse OpenLevel -- SaveSystem.md
- **Fontaine** (feu Dark Souls) : BP_FountainComponent + UI_FountainMenu ; 1re interaction = ActivateFountain (save sans soin ni reapparition), ensuite mini-menu ; Se reposer = OnFountainRest (soin + purge + OnWorldReset AVANT la save) ; FountainID par instance, passe au menu ; fontaine contextuelle = BP_Fountain_Actor.RequiredBossID (cachee tant que le boss n'est pas vaincu, WorldState.OnBossDefeated)
- **Mort/respawn** : HC.OnPlayerDeath -> PC.OnHeroDied (drop Essence, fade, restauration stats, GameMode.ApplyLoadedSave)
- **Corruption** : phase 1 plafond 50 / phase 2 plafond 100 -- Combat_StatusEffects.md
- **Hero 3D** : Mesh = SKM_Manny_Simple INVISIBLE (porte ABP_Manny_Platforming, pas ABP_Unarmed) ; visuel = composant HeroVisual (SK_Hero, retarget RTG_Manny_To_Hero) ; armes attachees a HeroVisual/HandGrip_R ; Rotation Rate Z = -1
- **Camera** : SpringArm 350, Z 60, Lag 8 ; IA_Look dans le PC
- **Inputs** : IMC_Gameplay / Radial / Menu / Dialogue / Cutscene ; source unique Content/Input/InputActions/
- **Magie** : BP_MagicComponent, deite C1 = Lumina ; icone des sorts = FSoM_SpellData.Icon (DT_Spells)
- **Motion Warping** (plugin, 16/12) : heros en lock-on = RotateTowardLockTarget pose la cible AttackTarget, piste Warp (30 % du montage) sur les montages d'attaque, bUseControllerRotationYaw coupe pendant l'attaque (retabli par ResetCombo). Ennemis : PAS de Motion Warping (anims sur le composant SkeletalMesh secondaire, pas de root motion) -> boss = focus IA + RotationRate (TurnRate 120 hors attaque, AttackTurnRate 25 du composant de patterns pendant une attaque via SetAttackTurning ; attaque lancee seulement face au heros, MaxFacingAngle dans BTTask_RunEnemyPattern)
- **Radial** : PC.OpenRadial si WorldState.IsFeatureUnlocked("Radial") (sauvegarde), ralenti RadialTimeDilation 0.15 ; UI_Radial_Main recoit HeroRef, noms = DT_Weapons.DisplayName ; un cran par appui (IMC_Radial) ; raccourcis = MagicComponent.Quickslots (source unique) -- RadialMenu_Architecture.md
- **Armes** : ligne DT_Weapons + BP enfant de BP_Weapon_Base (RowName) ; visuel = WeaponMesh (SkeletalMesh) ou WeaponStaticMesh (StaticMesh, ex. BP_Weapon_Axe) -- DT_Weapons.Mesh n'est pas lu ; ramassage = BP_WeaponPickup (BPI_Interactable, AddWeapon, deblocage radial, UI_TutorialMessage)
- **Combo** : file d'un coup dans ComboManager (bIsAttacking/BufferedInput), AN_ComboWindow -> OnComboWindow, esquive -> CancelCombo ; coup parfait = ANS_PerfectWindow -> bCurrentHitPerfect lu par BP_Weapon_Base (bonus propre, distinct du critique)
- **HUD cible** : BPI_Lockable.GetTargetInfo -> UI_TargetFrame (aucun cast sur BP_Enemy_Base) ; cible verrouillee = halo (HUD-LockOutline) : BPI_Lockable.GetLockMeshes (stencil 1 ennemi / 2 autre) -> PC.SetLockHighlight sur OnLockOnActivated/Deactivated, post-process MI_PP_LockHalo sur FollowCamera, masque par profondeur (tout ce qui est devant, murs compris) ; point de lock masque (PC.bShowLockDot) ; rotation camera coupee pendant l'esquive
- **Attaque** : HC.IA_Attack_Light/Heavy bloquees pendant roulade/dash (Is Rolling / Is Dashing) ; plus de CanAttack
- **Attaques ennemies** (ENEMY-Types) : BP_EnemyPatternComponent (Patterns S_EnemyPattern sur le CDO de l'enfant, Init au BeginPlay) + BTTask_RunEnemyPattern ; evenements d'attaque = AN_EnemyEvent -> BPI_EnemyEvents.HandleBossEvent ; mobs = BT_Enemy_Patterns ; acteurs generiques BP_SporeCloud / BP_EnemyProjectile_Homing ; vol = BP_FlyingComponent (Flying + plan horizontal + altitude par rayon, Land a la mort)
- **Ennemis** : stats dans BP_EnemyStatsComponent (GetStatValue/SetStatValue), InitStats(EnemyLevel) depuis une table de progression par type d'ennemi (DT_Prog_<Mob>) ; degats recus = max(1, Degats - Defense x 0.5) ; BehaviorTree par ennemi (lance par l'AIController) ; nouveau mob = parametrage de BP_Enemy_Base (AttackMontage / HitMontage / DeathMontage, coup au contact AN_EnemyContactHit -> DoContactHit) ; poses via BP_EnemySpawnPoint (recree sur OnWorldReset) ; mob C1 = BP_Enemy_Lapyn ; mobs C2 en test = BP_Enemy_Sporgnon (spores), BP_Enemy_Dardelle (vol, dard tire)
- **Boss** : BP_Enemy_Boss_Base (rencontre, phases, reset a la mort du heros, UI_BossBar) + BP_EnemyPatternComponent (BossPatterns) ; boss vaincus dans BP_WorldStateComponent (HC, BPI_Saveable) ; combat tutoriel = SetStatBounds(HealthCurrent, 1, Max) + soin BP_NPC_Pretresse ; carte de test /Game/Maps/Test/L_Boss1Test
- **Carte C1** : /Game/Maps/L_C1_Zone01 (blocs, ouverte par le menu via GameInstance.GameplayMap) : depart + Fountain_C1_Depart -> 3 Spawn_Lapyn + hache -> arene Boss1 + Pretresse + Fountain_C1_Boss1 (post-boss)
- **Pipeline art** : conventions et import scripte dans ART_Pipeline.md ; suivi ART_Pipeline_Session.md ; materiau maitre /Game/Art/Materials/M_Master_PBR + MI_<Asset> ; pilote Lapyn dans /Game/Art/Mobs/Lapyn/
- **UE5.9** : migre le 15/12/2026 (sauvegarde 5.7 : D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15) ; asset sauve en 5.9 = illisible en 5.7

---

## Jalons completes

Historique complet : Docs/Roadmap_Gameplay.md. Derniers :
- [x] COMBAT-LockOnRefacto VALIDE PIE (09/06/2026)
- [x] ART-Pipeline Phases 1-3 COMPLET (14-15/12/2026) -- pilote Lapyn du concept au mob anime
- [x] INFRA-MigrationUE59 COMPLET (15/12/2026) -- projet en UE5.9, MCP officiel, import art scripte
- [x] INFRA-RetraitUnrealClaude COMPLET (15/12/2026) -- Claude Code modifie les BP, Nico valide
- [x] ART-Hero (modele provisoire) VALIDE PIE (15/12/2026) -- chaine Art/Source/Hero/chaine_hero.sh + Outil_Greffe.bat
- [x] ENEMY-Base VALIDE PIE (15/12/2026) -- BP_EnemyStatsComponent + niveau par ennemi, lock-on robuste a la mort de cible, purge avant save
- [x] HUD-LockOnTarget + HUD-Quickslots VALIDE PIE (15/12/2026) -- point de lock (LockDotOffset), cadre cible UI_TargetFrame, icones quickslots + cooldown
- [x] COMBAT-InputBuffer VALIDE PIE (15/12/2026) -- file d'un coup, AN_ComboWindow a 65 % des coups legers, esquive = CancelCombo
- [x] COMBAT-PerfectHit VALIDE PIE (15/12/2026) -- ANS_PerfectWindow, coup suivant immediat a 1.4 + degats x1.3, cible UI_PerfectHitCue, anti-matraquage
- [x] COMBAT-DegatsCritique + QA-NettoyagePreBoss1 VALIDE PIE (15/12/2026) -- degats = Attaque x CoeffArme x crit (plafond 75 %), anti multi-touche, coups lourds/2H qui touchent, logs propres
- [x] ENEMY-Boss1 VALIDE PIE (16/12/2026) -- Mante de quartz (3 patterns, phase 2), combat tutoriel sans mort + soin de la Pretresse, boss vaincu sauvegarde, epee de depart equipee
- [x] COMBAT-Rotations (Motion Warping heros, rotation boss) VALIDE PIE (16/12/2026)
- [x] COMBAT-Hache1H VALIDE PIE (16/12/2026) -- hache StaticMesh (WeaponStaticMesh), DT_Combo_Axe, BP_WeaponPickup + UI_TutorialMessage, deblocage radial, surbrillance radial corrigee
- [x] UI-RadialRefacto (points 1-10) VALIDE PIE (16/12/2026)
- [x] SYS-FixSaveMagie VALIDE PIE (16/12/2026) -- save/load de la magie remis dans le bon sens, deites debloquees, niveaux, talents, raccourcis sauvegardes
- [x] SYS-LoadGame VALIDE PIE (16/12/2026) -- page d'accueil (Nouvelle partie / Reprendre / Effacer), chargement au lancement, rechargement apres mort = etat sauve, arme equipee restituee
- [x] MAP-C1Level VALIDE PIE (16/12/2026) -- L_C1_Zone01, Lapyn jouable, reapparition des ennemis (BP_EnemySpawnPoint), activation = save / repos = soin + reapparition, fontaine post-boss
- [x] **CYCLE 1 COMPLET (16/12/2026)** -- jouable de bout en bout
- [x] QA-DettesC1 VALIDE PIE (17/12/2026) -- CanAttack supprime (attaque bloquee pendant roulade/dash), roulade en lock-on vers l'input, point de lock suivi pendant l'esquive, Eclats du Boss1 enfin tires (bug de boucle) + tete chercheuse, Fauche 3.2 s
- [x] HUD-LockOutline VALIDE PIE (17/12/2026) -- halo flou rouge sombre autour de la cible verrouillee (GetLockMeshes + stencil, M_PP_LockHalo), masque par profondeur, point de lock masque
- [x] ART-Mobs VALIDE PIE (17/12/2026) -- Sporgnon (champignon) + Dardelle (guepe) generes de A a Z, BP_Enemy_Sporgnon / BP_Enemy_Dardelle, carte /Game/Maps/Test/L_MobsTest
- [x] ENEMY-Types VALIDE PIE (17/12/2026) -- patterns du boss generalises aux mobs (BP_EnemyPatternComponent, BT_Enemy_Patterns), Sporgnon nuage de spores, Dardelle dard tire a tete chercheuse + vrai vol (BP_FlyingComponent)

## Jalon en cours

CYCLE 2 planifie le 17/12/2026 : C2a Sortie du village (2 zones + Boss1) puis C2b Montagne de Gnome (2 zones + Boss2, forge, arc). Plan complet en 6 phases : Docs/Roadmap_Gameplay.md, section CYCLE 2. Aucun jalon de code en cours.

## Prochaine session

1. **SESSION-ZonesA1** (claude.ai, design) : les 6 zones C2, fontaines, mobs par zone, armes, forge cote montagne ; puis SESSION-ArmesMana, DESIGN-Items, SESSION-Economie (legere), SESSION-LoreDeites (Gnome)
2. En parallele cote Claude Code, Phase 1 (som-jalon-design avant chaque jalon) : SYS-FixSaveFontaines, ANIM-Pass1-Tech, UI-PauseMenu, SYS-Items + UI-Inventory, SYS-Consumables, SYS-StatusEffects, SYS-WeaponXP
3. Animations du heros : Nico cherche une source ou un outil pilotable par Claude -> ANIM-Pass1-Hero (Phase 4) ; COMBAT-ArmesTuning toujours apres

## Dettes techniques

### C1 -- reglages restants (a l'oeil, jalons dedies)
- **COMBAT-ArmesTuning** : Hache1H (boite de frappe, position sur HandGrip_R), fenetres ANS_PerfectWindow (0.2 s), reperes de collision des coups lourds et 2HSword (35-55 %), taux de critique -- a refaire si nouvelles animations
- **Lapyn** : pas de son ni de VFX ; equilibrage -> SYS-ZoneLevel
- **L_C1_Zone01** : geometrie placeholder (rectangles) -> vraie region MAP-VillageExit (C2a)
- **Boss1 polish** : Eclats (HomingDuration 0.5 / HomingAcceleration 3000) et Fauche (3.2 s) a affiner a l'oeil
- **Placeholders Boss1** : eclats (cone moteur), animation + VFX de soin, modele de la Pretresse

### Nettoyage opportuniste (quand on touche le BP)
- **IA_Dodge : LastAxisX/Y jamais remis a zero** au relachement du stick (IA_Move Triggered seulement) -> la roulade peut partir dans la derniere direction tenue
- **Widget du point de lock masque mais conserve** : PC.ReceiveTick (UpdateLockOnRotation) et IA_SwitchTarget testent IsValid(LockOnIndicatorWidgetRef) -> basculer sur bisLockOnActive avant de supprimer le widget
- **HandleBossEvent a renommer HandleEnemyEvent** (BPI_EnemyEvents) : RenameGraph laisse les evenements des implementeurs orphelins -> recreer les evenements de Boss1, Sporgnon, Dardelle
- **BP_Boss1_Shard** -> migrer vers BP_EnemyProjectile_Homing (logique dupliquee)
- **Focus IA garde apres perte d'aggro** (Dardelle revient en regardant le heros) -> ClearFocus dans BTService_CheckAggroDistance
- **Montage de roulade sans OnInterrupted** : si un autre montage la coupe, Is Rolling / bIsInvincible restent a true (les attaques sont desormais bloquees pendant la roulade, risque residuel)

### C2 et plus
- **Rename ABP_Manny_Platforming -> ABP_Hero** -> ANIM-Pass1-Tech (C2, Phase 1)
- **Decalage tete/col du hero en posture epee** : reduire la rotation du cou dans les ops du retarget (reglages par chaine obsoletes en 5.9) -> ANIM-Pass1-Tech (C2, Phase 1)
- **BP_StatusEffectComponent** -> SYS-StatusEffects (C2, Phase 1)
- **DiscoveredWeapons par defaut via Details panel HC** -> migrer vers BeginPlay -> SYS-FixSaveFontaines (C2, Phase 1)
- **HUD Designer : TextBlock_Essence et CorruptionBar hors Overlay/SizeBox standard** -> UI-HUDPolish (C4)
- **Calibrage couts purge Corruption** -> SESSION-Economie
- **ANIM-DeathMontage** -> ANIM-Pass1-Tech (C2, Phase 1)
- **Mob porteur Essence** -> SYS-EssenceMana-Full (C2a)
- **CollectSaveData recree la save a chaque fontaine** : ActivatedFountains ne garde que la derniere -> SYS-FixSaveFontaines (C2, Phase 1, avant MAP-VillageExit)
- **MAGIC-TreeModule** -> C2b, sur le systeme generique SYS-TalentTree
- **Calibrage EssenceDrop par niveau ennemi** (DT_Prog_*) -> SESSION-Economie
- **BP_EssenceOrb ItemDropChance hardcode 0.5** -> DT_Item, SYS-Items (C2, Phase 1)
- **UI_FountainMenu Menu Inventaire stub vide** -> UI-Inventory (C2, Phase 1 ; meme ecran que le menu pause)
- **BPI_Interactable : priorite entre interactables superposees** -> UI-InteractPriority (C2a)
- **Bonus coup parfait en variables ComboManager** (PerfectHitPlayRate / PerfectHitDamageMultiplier) -> stats + arbres de talents d'armes (SYS-TalentTree / FORGE-Draft, C2b)

---

## Regles transverses (detail et gotchas par systeme : Systemes_Reference.md)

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

---

## Comment demarrer une session

### Session claude.ai
1. Nico dit : "on travaille sur SoM"
2. Lire CLAUDE.md + Journal_Modifications.md
3. Si la session touche un BP specifique : lire sa fiche dans Docs/Blueprints/
4. Resume etat actuel + proposition suite

### Session Claude Code
1. Nico dit : "on reprend" / "on travaille sur SoM"
2. Lire CLAUDE.md + Journal_Modifications.md (+ ART_Pipeline_Session.md pour le pipeline art)
3. Si l'editeur UE5.9 est ouvert : le MCP `unreal59` donne acces aux graphes, a la compilation, a la PIE et aux logs

---

*Derniere mise a jour : 17/12/2026 (planification C2)*
