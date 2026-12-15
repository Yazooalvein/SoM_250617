# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 15/12/2026 -- ENEMY-Base -- VALIDE PIE

#### Lock-on a la mort de la cible -- VALIDE PIE
- PC.UpdateLockOnUIIndicator : IsValid(CurrentTarget) avant le message IsDeadOrDestroyed ; cible invalide ou morte -> indicateur Hidden
- LockOn Tick : cible invalide ou morte -> HandleTargetDeath ; hors portee -> DeactivateLockOn
- DetectAvailableTargets / SelectInitialTarget : IsValid avant chaque message BPI_Lockable
- DeactivateLockOn : appelle toujours OnLockOnDeactivated, puis CurrentTarget = null
- Bug resolu : 124 erreurs/s "pending kill" quand la cible verrouillee meurt, et lock qui reste actif sans ennemi. Cause : message BPI_Lockable envoye a un acteur pending kill (IsValid teste apres le message, ou pas du tout). Fix : IsValid imbrique AVANT chaque message.

#### Fontaine : purge avant la save -- VALIDE PIE
- GameMode : WriteSaveAndApplyFountainEffects scinde en ApplyFountainEffects (HP/MP/ST au max + PurgeCorruption(0)) et WriteSave (SaveGameToSlot)
- OnFountainRest : ApplyFountainEffects -> CollectSaveData -> CollectFountainTransform -> WriteSave : la save contient l'etat soigne et purge
- PurgeCorruption etait deja branche cote GameMode : la dette "UI_FountainMenu PurgeCorruption non branche" etait perimee

#### Stats ennemis par niveau -- VALIDE PIE
- Nouveau composant BP_EnemyStatsComponent (/Game/Characters/Enemies/Components/) : TMap StatValues, GetStatValue / SetStatValue / OnStatChanged, InitStats(Level) depuis ProgressionTable (repli sur le niveau inferieur existant, avec message)
- S_EnemyStatsRow + DT_Prog_EnemyBase (niveaux 1 a 3) dans /Game/Characters/Enemies/Data/
- BP_Enemy_Base : composant EnemyStats + variable EnemyLevel (Instance Editable) ; CurrentHealth et MaxHealth supprimes
- Degats recus = max(1, Degats - Defense x 0.5) ; la mort se declenche une seule fois dans ReceiveDamage (plus dans le Tick) ; SetLifeSpan 0.1 au lieu de DestroyActor
- EssenceDrop lu dans la table (15/20/27) ; BP_Enemy_Sword01 inflige l'Attaque de son porteur (au lieu de 5 fixe)
- Defense abaissee apres playtest : 2/4/6 (au lieu de 5/7/9)
- Debug : DrawDebugString "Nv X  PV a/b" au-dessus de chaque ennemi

#### Epee du hero qui blesse le hero -- CORRIGE (a confirmer en jeu)
- Diagnostic temporaire dans HC.ReceiveDamage : 5 coups de 5 degats avec causer=BP_Weapon_Sword0, instigator=PlayerController
- BP_Weapon_Base : l'overlap n'envoie ReceiveDamage que si OtherActor != Owner et Degats > 0 ; TryDealDamage compare les acteurs (plus les DisplayName)
- Cause exacte du passage du filtre par DisplayName non identifiee ; le diagnostic reste en place jusqu'a confirmation

#### Nettoyage debug
- DebugPrintVar retires : BP_Enemy_Base (EnableWeaponCollision, EquipWeapon, OnSelfUnlocked), BP_Weapon_Base (Enable/DisableWeaponCollision), BP_CombatLockOnComponent (DetectAvailableTargets)
- BP_EssenceOrb n'appelait deja plus de debug

#### Dettes restantes
- PrintString DIAG dans HC.ReceiveDamage : retirer quand plus aucun causer=BP_Weapon_Sword0 dans les logs
- Debug a retirer avant MAP-C1Level : DrawDebugString + DrawDebugSphere (BP_Enemy_Base), prints BTTask_PerformAttack (~870 lignes/min), "Se Reposer : Regen + Save" (UI_FountainMenu), "SetStatValue called for" (AttributeSet)
- Niveau ennemi fixe par la zone -> SYS-ZoneLevel
- Calibrage Essence par niveau -> SESSION-Economie
- Warnings HandGrip_R : instances BP_Enemy_Base posees sans SkeletalMesh
- ObjectTypeQuery3 dans DetectAvailableTargets : probablement Pawn et non PhysicsBody, a verifier

#### Etat final
Les ennemis ont un niveau et des stats en table, le lock-on survit a la mort de sa cible, la fontaine purge avant de sauvegarder : ENEMY-Boss1 est debloque.

### 15/12/2026 -- ART-Hero (modele provisoire) -- VALIDE PIE

#### Generation du hero -- OK (provisoire)
- Concept Nico -> Qwen-Image-Edit 2511 GGUF local (ComfyUI) : planche corps (col roule, tete mannequin) + planche tete separees
- TRELLIS.2 x2 (corps, tete) ; visage reprojete dans Blender ; tete greffee dans le col (t06_01) ; StdGEN essaye puis abandonne
- Nettoyage 30K tris + texture 2048 (t07_01), squelette aux noms UE Mannequin (t07_02), skin auto, export FBX scene en cm (t07_05)
- Scripts : Art/Source/Hero/ ; chaine complete en 1 commande : `bash Art/Source/Hero/chaine_hero.sh` (~1 min)

#### Outil Greffe Heros -- OK
- Art/Source/Hero/Outil_Greffe.bat : Blender avec panneau « Greffe » (hauteur/avance/lateral cm, echelle, inclinaisons, vues), Valider -> greffe_hero.json
- t06_01 relit greffe_hero.json ; reglage Nico : hauteur +5,4 / avance -4,5 / lateral +0,2 cm

#### Integration UE -- VALIDE PIE
- /Game/Art/Characters/Hero/ : SK_Hero, SK_Hero_Skeleton (sockets HandGrip_R/L), T_Hero_BC, MI_Hero (deux faces) ; Rig/ : IK_Manny_ForHero, IK_SK_Hero, RTG_Manny_To_Hero, ABP_Hero_RetargetFromParent
- BP_SoM_HeroCharacter : Mesh = SKM_Manny_Simple invisible (ABP_Manny_Platforming inchange, tick pose toujours) ; nouveau composant HeroVisual (SK_Hero, enfant de Mesh) retargete a l'execution ; EquipWeapon attache l'arme a HeroVisual / HandGrip_R
- PIE : arme en main, 0 erreur de log
- Bug resolu : hero a 76-91 m d'altitude -- cause : FBX exporte depuis une scene en metres -> os root a l'echelle 100 ; fix : scene passee en cm + apply_scale_options=FBX_SCALE_NONE (t07_05)
- Bug resolu : tete decalee / cou penche -- cause : auto-alignement du retarget penchait le cou de 23 deg ; fix : reset de la pose de retarget sur spine/neck/head/clavicules
- Bug resolu : os du cou trop bas -- cause : menton detecte par la couleur de peau, fausse par le cou cache dans le col ; fix : t06_01 ecrit SK_Hero_reperes.json, lu par t07_02
- Bug resolu : arme mal placee -- cause : arme attachee au Mesh Manny (mains a ~18 cm de celles du hero) ; fix : sockets HandGrip sur SK_Hero_Skeleton + attache a HeroVisual

#### Dettes restantes
- Decalage tete/col en posture epee une main (le cou plie, la tete sort du col) : reduire la rotation du cou dans les ops du retarget UE5.9 (les reglages par chaine sont obsoletes) -> ANIM-Pass1 (C2)
- Hit flash sur Mesh plus visible (Mesh invisible) -- deja abandonne
- Hero a refaire par des artistes en cas de vente (art IA non commercial)

#### Etat final
Nouveau hero provisoire en jeu, chaine art rejouable en une commande ; place a ENEMY-Base.

---

### 15/12/2026 -- INFRA-RetraitUnrealClaude -- COMPLET

#### Retrait de l'agent UnrealClaude -- OK
- Plugins/UnrealClaude/ (169 fichiers, 138 Mo) et Content/UnrealClaude/Scripts/ (10 scripts) supprimes ; entree du plugin retiree du .uproject
- Docs/Session_UnrealClaude.md archive dans Docs/Archives/ (fige)
- CLAUDE.md : « Workflow dual-agent » remplace par « Workflow Claude » (regles de modification Blueprint), protocole des fiches Blueprint allege, sections agent supprimees, demarrage de session Claude Code
- Docs/Blueprints/INDEX.md, Project_Architecture_Index.md : references a l'audit agent remplacees par la regeneration depuis le graphe reel
- Skills som-session-start et som-commit-protocol : regles Blueprint « Claude Code modifie, Nico valide », plus d'audit agent ; copies dans Docs/Skills/

#### Allegement de la doc lue en debut de session -- OK
- CLAUDE.md 30 Ko -> 13 Ko : detail des systemes et gotchas deplaces tels quels dans Docs/Architecture/Systemes_Reference.md ; CLAUDE.md garde une carte, les regles transverses, les dettes
- Journal 28 Ko -> 11 Ko : entrees jusqu'au 14/12/2026 archivees dans Docs/Archives/Journal_Modifications_2025-2026.md
- Skill som-commit-protocol adapte (carte + Systemes_Reference.md, ~5 entrees de journal)

- .gitignore : Docs/Registry/ (essai de dashboard abandonne) et Content/Art/Test/ (essais pipeline art)

#### Decision (Decisions.md)
- Claude modifie les Blueprints via MCP UE5.9 (lecture, presentation, compilation, PIE) ; Nico valide avant commit

#### Dettes restantes
- Skills som-session-start / som-commit-protocol : versions locales mises a jour ; a re-uploader sur claude.ai par Nico (sinon la synchro les ecrase)
- Fiches Docs/Blueprints/ au format allege : a regenerer au fil des jalons (BP_SoM_HeroCharacter deja PERIME)

#### Etat final
Plus d'agent UnrealClaude : Claude Code travaille directement sur les Blueprints du projet UE5.9.

---

### 15/12/2026 -- INFRA-MigrationUE59 -- COMPLET

#### Migration du projet principal -- OK
- Sauvegarde complete du projet 5.7 (git compris, sans caches) : D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15 (12 710 fichiers, 1,67 Go)
- SoM_250617.uproject : EngineAssociation 5.9, UnrealClaude desactive (binaires 5.7 seulement), PythonScriptPlugin active, dossier de plugins Reallusion (vide) retire -- commit 8d4a507
- Ouverture en UE 5.9.0 : 66/66 Blueprints compilent sans erreur ni avertissement ; log de chargement identique a la copie testee
- Assets non resauves en masse : chaque asset passe au format 5.9 a sa prochaine sauvegarde

#### Lapyn remplace dans le projet -- OK
- M_Master_PBR + assets Lapyn copies depuis la copie 5.9 ; ancien SK_Lapyn consolide dans le nouveau (l'acteur de NewMap suit), anciens assets supprimes (dont M_Lapyn Phong et SK_Lapyn_PhysicsAsset), nouveaux deplaces dans /Game/Art/Mobs/Lapyn/, redirecteur corrige -- commit 4ca68ee
- /Game/Art/Mobs/Lapyn/ : SK_Lapyn, SK_Lapyn_Skeleton, A_Lapyn_* (5), MI_Lapyn, M_Lapyn_Bouche, T_Lapyn_BC/N/ORM/E

#### Dettes restantes
- Role de l'agent UnrealClaude (desactive en 5.9) et workflow dual-agent a transposer au MCP officiel -> a trancher
- Acteur Lapyn de NewMap (Content/__ExternalActors__/Maps/NewMap/8/N4/) jamais versionne -> a trancher avec Nico
- Copie SoM_250617_UE59 : supprimee le 15/12/2026

#### Etat final
Projet en UE5.9, pilotable par Claude Code via le MCP officiel ; Lapyn PBR avec veines dans le jeu.

---

### 15/12/2026 -- Migration UE5.9 VALIDEE + veines Lapyn

#### Test PIE copie 5.9 -- OK (pas de regression)
- Erreurs PIE : 3 x 124 Blueprint Runtime Errors dans BP_SoM_PlayerController.UpdateLockOnUIIndicator (Cast BPI_Lockable / GetLockSocketName, Cast BP_Enemy_Base, Branch) + avertissement HandGrip_R (BP_Enemy_Base sans Skeletal Mesh)
- Memes erreurs reproduites en 5.7 par Nico -> independantes de la migration
- Cause : cible verrouillee tuee puis detruite, CurrentTarget garde l'acteur detruit -- OnLockableTargetDied -> HandleTargetDeath non branche (dette ENEMY-Base), UpdateLockOnUIIndicator sans garde IsValid(CurrentTarget)
- Migration UE5.7.4 -> UE5.9 validee par Nico

#### Veines violettes + croc blanc Lapyn -- VALIDE (copie 5.9)
- Cause de l'absence : TRELLIS.2 n'a pas genere les veines fines du concept (texture brute : violet aux yeux seulement) ; croc peint mauve
- Art/Source/Lapyn/t12_02_veines.py : bake EMIT d'un masque procedural en espace objet (veines Voronoi cassees par zones + ellipse du croc), composition BC / ORM + nouveau masque T_Lapyn_E
- Bug resolu : grillage de veines sur toute la tete -- cause : aretes de Voronoi fermees + plaques trop larges -- fix : aretes cassees par un bruit, plaques resserrees (couverture 7,7 % -> 0,94 %)
- Bug resolu : barres blanches autour du croc -- cause : boite de selection englobant les levres (aussi avancees que le croc) -- fix : ellipse X/Z
- M_Master_PBR : emission optionnelle (switch statique UseEmissive=false par defaut, Emissive R x EmissiveColor x EmissiveStrength) ; MI_Lapyn l'active (force 8)

#### Dettes restantes
- Migration effective du projet principal (depot) vers UE5.9 + sauvegarde sur D: avant
- Garde IsValid(CurrentTarget) dans UpdateLockOnUIIndicator + binding OnLockableTargetDied -> HandleTargetDeath -> ENEMY-Base
- Reporter Lapyn (veines, MI_Lapyn) et M_Master_PBR dans le projet migre

#### Etat final
Migration UE5.9 validee sur copie ; Lapyn conforme au concept (veines, croc) dans la copie 5.9.

---

### 15/12/2026 -- Test migration UE5.9 (copie SoM_250617_UE59) -- PARTIEL (PIE a faire)

#### Audit de la copie -- OK
- Copie `C:\Users\nmarc\Documents\Unreal Projects\SoM_250617_UE59` ouverte en UE5.9 (hors git, UnrealClaude desactive, PythonScriptPlugin active)
- MCP officiel UE5.9 joignable par Claude Code (serveur `unreal59`, http://127.0.0.1:8000/mcp), Python editeur executable
- 66/66 Blueprints (BP, widgets, AnimBP) compilent sans erreur ni avertissement
- Log de chargement : avertissement FSoM_SpellData sur BP_Spell_Base deja present en 5.7 ; M_LP_RPGWepons_01 (Dev/SandBox) non compile en SM6 ; navmesh recree

#### Renommage clips Lapyn par script -- OK (copie)
- SK_LapynArmature_A_Lapyn_* -> A_Lapyn_* via AssetTools.rename_assets : squelette conserve, 0 redirecteur, sauvegarde

#### Import scripte Lapyn -- OK (copie, /Game/Art/Test/Lapyn_Import/)
- SkeletalMeshToolset.ImportFile (sans Physics Asset) + TextureToolset.ImportFile + reglages N/ORM + renommage clips, enchaines en Python
- Identique a l'import manuel : 11 os, 5 934 sommets, bounds, 2 slots, 5 clips (memes durees/images)

#### Materiau maitre PBR -- OK (copie)
- /Game/Art/Materials/M_Master_PBR (BaseColor, Normal, ORM Masks -> AO/rugosite/metal) + MI_Lapyn assignee au SK_Lapyn de test ; capture : fourrure mate avec AO
- Bug resolu : M_Lapyn de l'import n'utilisait pas l'ORM -- cause : Interchange cree des instances de FBXLegacyPhongSurfaceMaterial (BC + N) -- fix : materiau maitre PBR + MI par asset
- Bug resolu : M_Master_PBR ne compilait pas -- cause : DefaultTexture/DefaultWhite absents en 5.9 -- fix : DefaultDiffuse, FlatNormal, DefaultDiffuse_TC_Masks

#### Decisions (Decisions.md + ART_Pipeline.md)
- Materiau maitre PBR unique + MI_<NomAsset> par asset ; materiaux d'import FBX non gardes
- Import scripte via MCP UE5.9 documente (ART_Pipeline.md, « Import scripte (UE5.9) »)

#### Dettes restantes
- Lapyn du projet 5.7 : ORM non branche (materiau Phong) -> corrige a la migration, ou MI a la main en 5.7
- Test PIE de la map C1 dans la copie 5.9 -> avant de trancher la migration
- Assets de la copie (sauves en 5.9) non reportables dans le repo tant que le projet principal reste en 5.7

#### Etat final
UE5.9 + MCP officiel valides sur copie pour le pipeline art (renommage, import, materiau) ; migration du projet principal suspendue au test PIE.

---

### 15/12/2026 -- ART-Pipeline Phase 3 (pilote Lapyn) -- COMPLET

#### Lapyn, du concept au mob anime dans UE5.7 -- VALIDE (pose en niveau)
- T09 : generation TRELLIS.2 depuis le concept, silhouette validee par Nico
- T10 : nettoyage Blender (echelle 1,05 m, origine au sol, decimation, queue, PBR, bake depuis SK_Lapyn_high) -- QA game OK
- T11 : bouche decoupee par script (t11_05_bouche.py), rig 11 os par script (t11_02_rig.py) -- root/body non-deform, body_squash porte l'ecrasement, 2 chaines d'oreilles, queue, machoire ; rig_check PASS
- T11 : 5 clips (Idle, Hop, Attack_Bite, Hit, Death) generes depuis anims_lapyn.json par Art/Pipeline/Blender/anim_build.py, valides sur video par Nico
- T12 : export FBX (t12_01_preparer_export.py + preset unreal_skeletal), import manuel dans /Game/Art/Mobs/Lapyn/ (8 554 tris, 11 os), 5 clips joues, acteur pose au sol en niveau
- Bug resolu : machoire fermait la bouche en rotation positive -- cause : roll de l'os -- fix : align_roll((0,0,-1))
- Bug resolu : pics dans la bouche ouverte -- cause : sommets de la levre basse sans poids machoire -- fix : groupe levre_bas marque au moment de la decoupe
- Bug resolu : oreilles etirees en ailes a l'ecrasement -- cause : heritage de l'echelle non uniforme de body -- fix : ecrasement porte par body_squash, appendices decales sur la surface
- Bug resolu (faux) : Lapyn flotte dans l'editeur d'animation -- cause : sol de preview Persona au bas des bounds gonflees par le Physics Asset -- en niveau a Z=0 il est au sol

#### Decisions (Decisions.md + ART_Pipeline_Session.md)
- Rig et animation faits par Claude Code (script + JSON) pour les mobs simples ; SkinTokens non retenu pour Lapyn
- Import UE manuel tant que le plugin Python Editor Script n'est pas active
- Assets UE de Lapyn versionnes (Content/Art/Mobs/Lapyn/) ; /Game/Art/Test/ reste hors repo

#### Dettes restantes
- Sequences importees sous le nom SK_LapynArmature_A_Lapyn_* -> renommer en A_Lapyn_* apres migration UE5.9, par Claude Code (test MCP/Python)
- SK_Lapyn_PhysicsAsset auto surdimensionne -> alleger ou supprimer -> ENEMY-Base
- Notifies Attack_Bite (14/18/21) et Death (22) a brancher sur la logique ennemie -> ENEMY-Base
- Migration UE5.9 (MCP officiel, import scripte) a tester sur copie -> a trancher

#### Etat final
Pipeline art valide de bout en bout sur Lapyn : concept -> TRELLIS.2 -> Blender -> rig/anim par script -> UE5.7. Reste la Phase 4 (delegation Ollama, T13-T14).

---

### Entrees anterieures (17/06/2025 -> 14/12/2026)
Archivees dans Docs/Archives/Journal_Modifications_2025-2026.md

---

## Rappel
Pour la roadmap detaillee : voir Docs/Roadmap_Gameplay.md
Pour les decisions architecturales : voir Docs/Architecture/Decisions.md
Pour les stats et progression : voir Docs/Architecture/Stats_Progression.md
Pour les effets de statut et corruption : voir Docs/Architecture/Combat_StatusEffects.md
Pour l'economie et les drops : voir Docs/Architecture/Economy_Drops.md
Pour le lore et la narrative : voir Docs/Lore_ShadowOfMana.md
Pour la progression armes : voir Docs/Architecture/Weapons_Progression.md
Pour le systeme de save : voir Docs/Architecture/SaveSystem.md
Pour le detail des systemes et les gotchas : voir Docs/Architecture/Systemes_Reference.md

## Historique
- Creation : 17/06/2025
- Derniere mise a jour : 15/12/2026
