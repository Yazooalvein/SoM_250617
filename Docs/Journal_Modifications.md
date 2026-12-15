# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les ~5 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 15/12/2026 -- HUD-LockOnTarget + HUD-Quickslots + COMBAT-InputBuffer -- VALIDE PIE

#### Point de lock lumineux -- VALIDE PIE
- UI_LockOnIndicator : croix remplacee par T_UI_LockDot (point lumineux 24x24, teinte bleu clair)
- BPI_Lockable.GetLockDotLocation ; BP_Enemy_Base : centre capsule + LockDotOffset (Float, 30 cm, Instance Editable, cat. LockOn)
- PC.UpdateLockOnUIIndicator : cast BP_Enemy_Base + socket supprimes, projette GetLockDotLocation (dans IsValid + not dead) ; la camera vise toujours l'acteur (UpdateLockOnRotation inchange)

#### Cadre cible en haut au centre -- VALIDE PIE
- BPI_Lockable.GetTargetInfo (DisplayName, Level, HealthPercent) ; BP_Enemy_Base : EnemyName (Text, Instance Editable) ; Knight = "Chevalier"
- Nouveau widget UI_TargetFrame (/Game/UI/Widgets/Target/) : nom + "Nv X" + barre PV, Tick lit la cible du LockOn ; ajoute a UI_HUD_Main (ancre haut centre)
- Mini barre PV de l'ennemi masquee quand il est la cible verrouillee (UpdateHealthBarVisibility, appelee aussi par ReceiveDamage)

#### Icones quickslots avec cooldown -- VALIDE PIE
- FSoM_SpellData : champ Icon (Texture2D) ; DT_Spells : icones Lumina Heal/Attack/Buff/Debuff (T_Icon_Lumina_*, sources Art/Source/UI/)
- Nouveau widget UI_QuickslotIcon (/Game/UI/Widgets/Quickslot/) : SlotKey Up/Left/Right, icone + voile BottomToTop + secondes restantes (MagicComponent.SpellCooldowns)
- UI_HUD_Main : 3 quickslots en bas a droite ; lit PC.QuickslotUp/Left/Right

#### File des coups (style Dark Souls) -- VALIDE PIE
- ComboManager : bIsAttacking / bHasBufferedInput / BufferedInput ; HandleAttack met en file pendant un coup (1 appui, le dernier gagne)
- Nouveau notify AN_ComboWindow -> ComboManager.OnComboWindow (via GetComponentByClass sur le porteur, sans cast) : lance le coup en file
- Repere a 65 % des 5 coups legers (AM_Light_Sword_1/2, AM_2HSword_Light1/2/3) ; coups lourds sans repere : enchainement en fin de montage (ResetCombo)
- Fin de chaine : un appui relance un nouvel enchainement depuis Start
- Esquive (IA_Dodge acceptee) : CancelCombo + DisableWeaponCollision de l'arme
- Timer ResetCombo = longueur / 1.25 (vitesse reelle du montage) ; print "Reseting !" retire
- Bug resolu : erreurs "pending kill" / Accessed None sur BP_Enemy_Base.EnableWeaponCollision a la sortie de PIE. Cause : notify d'attaque ennemi apres destruction de SpawnedWeapon. Fix : IsValid(SpawnedWeapon) dans Enable/DisableWeaponCollision

#### Dettes restantes
- Quickslots en double : PC.QuickslotUp/Left/Right vs MagicComponent.QuickslotSlots (le HUD lit le PC) -> UI-RadialRefacto (C2)
- Coups lourds (AM_Heavy_Sword_1, AM_2HSword_Heavy1) et AM_2HSword_Light2/3 sans notify EnableCollision : pas de degats -> ANIM-Pass1 (C2)
- Position exacte de ComboWindow vs DisableCollision non verifiee par script : ajuster a l'oeil dans les montages

#### Etat final
Le lock affiche un point et un cadre cible, les sorts rapides montrent leur cooldown, les coups s'enchainent sans se couper : prochain jalon COMBAT-PerfectHit (design).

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
