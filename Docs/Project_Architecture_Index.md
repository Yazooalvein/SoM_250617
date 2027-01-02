# Index d'Architecture Technique -- Shadow of Mana (ARPG / UE5.9)

---

## Objectif

Table des matieres centrale de toute la documentation technique.
A mettre a jour a chaque creation ou modification de document.

---

## Documents principaux

| Systeme / Module | Document | Statut |
|---|---|---|
| Contexte IA / session | CLAUDE.md (racine) | Allege < 6 Ko le 19/12/2026 (INFRA-EconomieTokens) |
| Dettes techniques (ex-CLAUDE.md) | Docs/Dettes.md | Cree 19/12/2026 |
| Skills Claude SoM | .claude/skills/ (som-session-start, som-commit-protocol, som-jalon-design) ; Docs/Skills_Claude.md | Versionnes 19/12/2026 |
| Presentation generale | Docs/Presentation_Generale_du_Projet.md | A verifier |
| Index architecture (ce doc) | Docs/Project_Architecture_Index.md | Mis a jour 17/12/2026 |
| Journal des modifications | Docs/Journal_Modifications.md | Mis a jour 19/12/2026 -- 3 dernieres entrees |
| Journal archive | Docs/Archives/Journal_Modifications_2025-2026.md | Entrees 2025 -> 16/12/2026 (Boss1 et avant) |
| Roadmap gameplay | Docs/Roadmap_Gameplay.md | Mis a jour 17/12/2026 (planification C2 : C2a Sortie du village / C2b Montagne de Gnome) |
| Planning sessions | Docs/Planning_Sessions.md | A verifier |
| Lore | Docs/Lore_ShadowOfMana.md | Mis a jour 16/12/2026 (Mapmonde refaite, fosse + premier boss Acte 1) |
| Mappemonde | Docs/Lore/ (Mappemonde_SoM.png, _sans_texte.png, _plan.html, ebauche) | Cree 16/12/2026 |
| Sessions UnrealClaude (archive) | Docs/Archives/Session_UnrealClaude.md | Fige le 15/12/2026 -- agent retire |

---

## Architecture par module (dossier Docs/Architecture/)

| Module / Systeme | Fichier | Statut |
|---|---|---|
| Decisions architecturales & Patterns | Decisions.md | Mis a jour 19/12/2026 (INFRA-EconomieTokens) |
| Reference systemes (detail + gotchas, ex-CLAUDE.md) | Systemes_Reference.md | Cree 15/12/2026 |
| Carte de l'architecture (ex-CLAUDE.md) | Carte_Architecture.md | Cree 19/12/2026 |
| Regles BP / DSL / gotchas transverses (ex-CLAUDE.md) | Regles_BP.md | Cree 19/12/2026 |
| Journal ART archive | ../Archives/ART_Pipeline_Session_Journal_2026-12.md | Cree 19/12/2026 |
| Index inputs & controles | Input_Architecture.md | Mis a jour 21/05 |
| Radial Menu | RadialMenu_Architecture.md | Mis a jour 19/12/2026 (UI-RadialRefacto2 : onglets, QuickUseComponent) |
| Magic System | Magic_System.md | POC valide |
| Magic Progression | Magic_Progression.md | Design 26/05 |
| Weapons System | Weapons_System_Architecture.md | Stable |
| Weapons Progression | Weapons_Progression.md | Design 30/05/2026 |
| Combo System | Combo_System_Architecture.md | Stable |
| Stats System | Stats_Architecture.md | Stable |
| Stats & Progression design | Stats_Progression.md | Mis a jour 29/05/2026 |
| Effets statut & Corruption | Combat_StatusEffects.md | Mis a jour 29/05/2026 |
| Economie & Drops | Economy_Drops.md | Design valide 28/05 |
| Save System & Fontaine de Fee | SaveSystem.md | VALIDE PIE 03/06/2026 ; magie corrigee 16/12/2026 ; page d'accueil + chargement au lancement VALIDE PIE 16/12/2026 (SYS-LoadGame) ; activation / repos / fontaine post-boss 16/12/2026 (MAP-C1Level) |
| Combat System | Combat_Architecture.md | Stable |
| Damage & Collision | Damage_Collision_Architecture.md | Stable |
| Lock-On | LockOn_Architecture.md | Stable |
| HUD | HUD_Architecture.md | Stable |
| UI globale | UI_Architecture.md | A mettre a jour |
| Menus globaux | UI_GlobalMenu.md | A mettre a jour |
| IA globale | AI_Architecture.md | Stable |
| IA ennemis | Enemy_AI_Behavior.md | Partiel -- BT par ennemi depuis 16/12 (voir BP_AIController_Enemy_Base.md, BP_BossPatternComponent.md) |
| Ennemi melee | Enemy_MeleeAttack_Architecture.md | Stable |
| Ennemi health bar | Enemy_HealthBar_Architecture.md | Stable |
| Ennemi weapon collision | Enemy_WeaponCollision_And_Damage.md | Stable |
| Animation weapon | Animation_WeaponIntegration.md | Stable |
| Pipeline art 3D (export Blender -> UE5.7) | ART_Pipeline.md | Cree 14/12/2026 (extrait du doc ART-Pipeline claude.ai) |
| Pipeline art 3D -- suivi de mise en place (tests, decisions, journal) | ART_Pipeline_Session.md | Cree 14/12/2026 -- tenu par Claude Code |
| ENEMY-Boss1 -- fiche de design (boss, patterns, combat tutoriel) | Boss1_Design.md | Cree 16/12/2026 -- implemente, VALIDE PIE 16/12/2026 |
| COMBAT-Hache1H -- fiche de design (arme StaticMesh, ramassage, deblocage radial) | Hache1H_Design.md | Cree 16/12/2026 -- implemente, VALIDE PIE 16/12/2026 |
| Pipeline art 3D -- carte mentale (HTML, a ouvrir dans un navigateur) | ART_Pipeline_Map.html | Cree 15/12/2026 -- etat au 15/12/2026 (phases 1-2 OK, T09/T10 OK) |
| Gameplay de base | BasicGameplay_Architecture.md | Stable |
| Audio | (a creer -- AUDIO-C1SFX) | Pas commence |
| Quetes | (a creer -- NAR-QuestSystem C4) | Pas commence |
| Dialogue | (a creer -- NAR-DialogueSystem C4) | Pas commence |

---

## Jalons Cycle 1 -- etat synthetique (09/06/2026)

| Jalon | Statut | Notes C1 |
|---|---|---|
| J-LockOn, J-Camera, J-LockMove, J-TestBed, J-ComboFix | ✅ Complets | -- |
| COMBAT-CollisionFix | ✅ VALIDE PIE | -- |
| COMBAT-HitFeel | Partiel | 1a, 1b, 1c valides 27/12 ; 1d (coups forts, crochet) commite non valide, animations en pause |
| COMBAT-HitFlashEnemies | Abandonne (21/05/2026) | -- |
| COMBAT-CleanupDettes | ✅ Complet (27/05/2026) | -- |
| COMBAT-MovementFeel | ✅ VALIDE PIE | 19/12/2026 |
| COMBAT-Block | ✅ VALIDE PIE | 19/12/2026 |
| COMBAT-InputsUI | ✅ VALIDE PIE (23/05/2026) | -- |
| MAGIC-RadialMagie | ✅ VALIDE PIE (25/05/2026) | -- |
| MAGIC-ProgressionDesign | ✅ Design valide (25/05/2026) | -- |
| MAGIC-DataLayer | ✅ VALIDE PIE (25/05/2026) | -- |
| MAGIC-UnlockSystem | ✅ VALIDE PIE (27/05/2026) | -- |
| COMBAT-WeaponArchitecture | ✅ VALIDE PIE (29/05/2026) | -- |
| HUD-Core | ✅ VALIDE PIE (31/05/2026) | -- |
| DESIGN-StatsProgression | ✅ Design valide (28/05/2026) | -- |
| DESIGN-StatusEffects | ✅ Design valide (28/05/2026) | -- |
| DESIGN-Corruption | ✅ Design valide (28/05/2026) | -- |
| DESIGN-Economy | ✅ Design valide (28/05/2026) | -- |
| DESIGN-Lore | ✅ Design valide enrichi (30/05/2026) | -- |
| DESIGN-WeaponArchitecture | ✅ Design valide (29/05/2026) | -- |
| DESIGN-WeaponProgression | ✅ Design valide (30/05/2026) | -- |
| DESIGN-SaveDesign | ✅ Design valide (31/05/2026) | -- |
| COMBAT-SwordMoveset | ✅ VALIDE PIE (31/05/2026) | -- |
| SYS-CorruptionSystem | ✅ VALIDE PIE (31/05/2026) | calibrage +5/sort -> SESSION-Economie |
| SYS-EssenceMana | ✅ VALIDE PIE (02/06/2026) | drop au sol C1, mob porteur C2 |
| SYS-SaveGame | ✅ VALIDE PIE (03/06/2026) | BPI_Saveable, LastFountainTransform, overlap auto C1 |
| INFRA-BlueprintSnapshotLayer | ✅ COMPLET (04/06/2026) | -- |
| INFRA-MigrationUE59 | ✅ COMPLET (15/12/2026) | Projet en UE5.9, MCP officiel -- voir Decisions.md |
| INFRA-RetraitUnrealClaude | ✅ COMPLET (15/12/2026) | Claude Code modifie les BP, Nico valide -- voir Decisions.md |
| ART-Hero (modele provisoire) | ✅ VALIDE PIE (15/12/2026) | Manny invisible + HeroVisual, chaine Art/Source/Hero -- voir Decisions.md |
| ART-Bestiaire | 🟡 IMPORTE UE (20/12/2026) | 5 mobs/boss + Pretresse, process `Art/Pipeline/auto/`, fiches `Architecture/Bestiaire_Fiches_Anim.md` -- voir ART_Pipeline_Session.md |
| ART-Bestiaire cendre / sable | 🟡 PLACEHOLDERS (26/12/2026) | 11 ennemis de test dans `L_Test_CendreSable` -- voir ART_Pipeline_Session |
| ENEMY-Acte1 | 🟡 PIE AUTO (26/12/2026) | Mobs, tables et boss de l'acte 1 -- voir Blueprints/BP_Boss_Acte1.md, Architecture/Forge_Acte1_Proposition.md |
| ANIM-Pass1-Hero | 🔧 PARTIEL (02/01/2027) | etape A : coups epee 1M + esquive engagee ; tenue 3 ; 3e coup et locomotion a reprendre |
| COMBAT-HitFeel lot 2 (Corruption) | 🟡 PIE AUTO (28/12/2026) | eveil au Gardien, dash d'ombre offensif -- voir Blueprints/BP_CorruptionComponent.md |
| Recit lot 3 (fee, forgeron) | ✅ FAIT (28/12/2026) | BP_Fee, BP_NPC_Forgeron, BP_CinePurification, coup parfait -- voir Blueprints/ |
| QA-Acte1-Reglages | 🟡 PARTIEL (29/12/2026) | halo, PV, zones du Gardien, lame contre petits mobs valides ; chutes et cages en PIE auto -- voir Blueprints/BP_FallDamageComponent.md |
| SYS-StatSystem | ✅ VALIDE PIE (04/06/2026) | TMap stats, Option B GetStatValue |
| ENEMY-DropSystem | ✅ VALIDE PIE (06/06/2026) | BP_EssenceOrb vol auto + BP_ItemDrop stub |
| UI-FountainMenu | ✅ VALIDE PIE (07/06/2026) | BPI_Interactable, mini-menu, SetInputModeUIOnly |
| SYS-Consumables | ✅ VALIDE PIE (24/12/2026) | UseItem reel (0.6 s, annulable), bouton Utiliser, quantite + voile sur les raccourcis, sauvegarde apres usage |
| SYS-Items + UI-Inventory | ✅ VALIDE PIE (19/12/2026) | DT_Item, DT_EnemyDrops, inventaire porte / stock sauvegarde, BP_ItemDrop, page Objets |
| UI-RadialRefacto2 | ✅ VALIDE PIE (19/12/2026) | 3 onglets, BP_QuickUseComponent (UseSlot), quickslots generiques sauvegardes |
| UI-QuickslotAssign | ✅ VALIDE PIE (19/12/2026) | page Raccourcis, Assigner dans Objets / Magie, UI_QuickslotPicker, pas d'arme en raccourci |
| UI-GameMenu | ✅ VALIDE PIE (19/12/2026) | menu de jeu sans pause (T / Start), pages data-driven, accueil, camera decalee ; ex UI-PauseMenu |
| COMBAT-LockOnRefacto | ✅ VALIDE PIE (09/06/2026) | BPI_Lockable, HP bars hide/show, SwitchLockOnTarget corrige |
| SYS-FixSaveFontaines | ✅ VALIDE PIE (19/12/2026) | ActivatedFountainIDs dans WorldState, arme de depart au BeginPlay ; SYS-FountainTravel a concevoir |
| SYS-EssenceDrop | ✅ VALIDE EN JEU (21/12/2026) | Drop d'Essence persiste (WorldState.PendingEssence*, save), remplace a la 2e mort, recree au Continue ; respawn a la fontaine corrige |
| SYS-Shortcuts | ✅ VALIDE PIE (20/12/2026) | BP_Shortcut_Base + BP_Shortcut_Door (porte a barre), OpenedShortcutIDs dans WorldState ; echelle / ascenseur au greybox |
| SYS-ShortcutRockfall | ✅ VALIDE (23/12/2026) | BP_Shortcut_Rockfall, eboulis sur L_C2a_VillageExit_Habille |
| UI-InteractPrompt | ✅ VALIDE (23/12/2026) | BP_InteractionComponent + BPI_Interactable.GetInteractPrompt |
| ANIM-Pass1-Tech | ✅ VALIDE (23/12/2026) | ABP_Hero, HC.Die + AM_Death_FallForward / FallBackward |
| FORGE-Draft | ✅ VALIDE POC (23/12/2026) | DT_ForgeRecipes, WeaponProgress.UpgradeWeapon, BP_Forge_Actor, UI_Forge |
| SYS-TalentTree | ✅ VALIDE POC (23/12/2026) | DT_Talents, BP_TalentComponent, UI_WeaponTree |
| ART-Pipeline Phase 1 | ✅ COMPLET (14/12/2026) | T01/T03/T04 OK -- voir ART_Pipeline_Session.md |
| ART-Pipeline Phase 2 | ✅ COMPLET (14/12/2026) | T05 a T08 OK -- ComfyUI + TRELLIS.2, scripts dans Art/Pipeline/ComfyUI/ |
| ART-Pipeline Phase 3 | ✅ COMPLET (15/12/2026) | T09 a T12 OK -- pilote Lapyn, rig/anim par script (Art/Pipeline/Blender/), assets /Game/Art/Mobs/Lapyn/ |
| ENEMY-Base | ✅ VALIDE PIE (15/12/2026) | BP_EnemyStatsComponent, niveau par ennemi, purge avant save -- voir Decisions.md |
| HUD-LockOnTarget / HUD-Quickslots | ✅ VALIDE PIE (15/12/2026) | UI_TargetFrame, UI_QuickslotIcon, BPI_Lockable.GetTargetInfo -- voir Decisions.md |
| COMBAT-InputBuffer | ✅ VALIDE PIE (15/12/2026) | file d'un coup, AN_ComboWindow -- voir Decisions.md |
| COMBAT-PerfectHit | ✅ VALIDE PIE (15/12/2026) | ANS_PerfectWindow, UI_PerfectHitCue, bonus propre distinct du critique -- voir Decisions.md |
| COMBAT-DegatsCritique + QA-NettoyagePreBoss1 | ✅ VALIDE PIE (15/12/2026) | degats sur stats, critique plafonne, nettoyage debug -- voir Decisions.md |
| ENEMY-Boss1 | ✅ VALIDE PIE (16/12/2026) | patterns par composant, combat tutoriel, boss vaincu sauvegarde -- voir Decisions.md |
| MAP-C1Level | ✅ VALIDE PIE (16/12/2026) | L_C1_Zone01 en blocs, BP_EnemySpawnPoint, fontaines -- voir Decisions.md |
| QA-DettesC1 | ✅ VALIDE PIE (17/12/2026) | CanAttack supprime, roulade lock-on, point de lock pendant l'esquive, Eclats Boss1 -- voir Decisions.md |
| HUD-LockOutline | ✅ VALIDE PIE (17/12/2026) | halo de la cible verrouillee (GetLockMeshes, stencil, masquage par profondeur) -- voir Decisions.md |
| ART-Mobs (Sporgnon + Dardelle) | ✅ VALIDE PIE (17/12/2026) | mobs C2 generes par le pipeline art, BP_Enemy_Sporgnon / BP_Enemy_Dardelle, L_MobsTest -- voir ART_Pipeline_Session.md |

---

## Cycle 2 -- etat synthetique (17/12/2026)

| Etape | Statut | Notes |
|---|---|---|
| Planification C2 | ✅ DESIGN (17/12/2026) | C2a Sortie du village / C2b Montagne de Gnome, 6 phases -- voir Roadmap_Gameplay.md et Decisions.md |
| ENEMY-Types | ✅ VALIDE PIE (17/12/2026) | patterns generalises, Sporgnon, Dardelle, vol -- voir Decisions.md |
| Phase 0 (design) | Termine 19/12/2026 | SESSION-ZonesA1, ArmesMana, DESIGN-Items, Economie, LoreDeites (Zones_C2, Weapons_Progression, Items_Design, Economy_Drops s.10, Magic_Progression) |

---

## Regles de mise a jour

- Tout ajout de doc = ajouter ici
- Statut = reflete l'etat reel
- Nommage coherent avec les conventions du projet
- Decisions.md = a lire en debut de session pour respecter les patterns etablis

---

## Historique

- Creation : 17/06/2025
- MAJ 21/05/2026 : resynchro complete, jalons C1 ajoutes
- MAJ 26/05/2026 : ajout Magic_Progression.md, Planning_Sessions.md
- MAJ 29/05/2026 : jalons C1 remis a jour, ajout Stats_Progression.md + Combat_StatusEffects.md + Economy_Drops.md + Decisions.md
- MAJ 30/05/2026 : ajout Weapons_Progression.md
- MAJ 31/05/2026 : ajout SaveSystem.md, DESIGN-SaveDesign valide, HUD-Core complet
- MAJ 02/06/2026 : SYS-EssenceMana VALIDE PIE
- MAJ 03/06/2026 : SYS-SaveGame VALIDE PIE, SaveSystem.md mis a jour
- MAJ 09/06/2026 : SYS-StatSystem, INFRA-BlueprintSnapshotLayer, ENEMY-DropSystem, UI-FountainMenu, COMBAT-LockOnRefacto VALIDE PIE
- MAJ 15/12/2026 : ART-Pipeline Phase 3 COMPLET
- MAJ 15/12/2026 : INFRA-MigrationUE59 COMPLET
- MAJ 15/12/2026 : INFRA-RetraitUnrealClaude COMPLET ; CLAUDE.md allege (Systemes_Reference.md), journal archive
- MAJ 19/12/2026 : SYS-FixSaveFontaines VALIDE PIE
- MAJ 15/12/2026 : ART-Hero provisoire VALIDE PIE
- MAJ 15/12/2026 : ajout ART_Pipeline_Map.html (carte mentale du pipeline art)
- MAJ 14/12/2026 : ajout ART_Pipeline.md (conventions export Blender -> UE5.7) + ART_Pipeline_Session.md (suivi de mise en place)
- MAJ 14/12/2026 : ART-Pipeline Phase 2 COMPLET
- MAJ 16/12/2026 : MAP-C1Level VALIDE PIE -- C1 COMPLET (L_C1_Zone01, Lapyn, BP_EnemySpawnPoint, fontaine post-boss) ; fiches BP_Enemy_Lapyn et BP_EnemySpawnPoint creees
- MAJ 16/12/2026 : SYS-LoadGame VALIDE PIE (page d'accueil, chargement au lancement, LoadData remplace l'etat) ; fiches BP_SoM_GameInstance et UI_MainMenu creees
- MAJ 19/12/2026 : INFRA-EconomieTokens -- CLAUDE.md < 6 Ko (Carte_Architecture, Regles_BP, Dettes), journaux archives, skills dans .claude/skills/
- MAJ 17/12/2026 : planification C2 (Roadmap, Decisions, CLAUDE.md, Journal) ; section Cycle 2
- MAJ 16/12/2026 : UI-RadialRefacto + SYS-FixSaveMagie VALIDES PIE, fix materiau ennemis, jalon SYS-LoadGame ajoute (prochain), journal archive jusqu'a ENEMY-Boss1
- MAJ 19/12/2026 : UI-GameMenu VALIDE PIE (ex UI-PauseMenu : menu sans pause, pages a features, IMC_GameMenu) ; fiches UI_GameMenu creee, PlayerController et Hero mises a jour
- MAJ 19/12/2026 : UI-QuickslotAssign VALIDE PIE (page Raccourcis, pages Objets / Magie, widgets UI_QuickslotRow / UI_SpellRow / UI_QuickslotPicker ; migration quickslots validee) ; fiches UI_Shortcuts creee, UI_GameMenu, BP_ItemDrop, BP_QuickUseComponent mises a jour
- MAJ 19/12/2026 : UI-RadialRefacto2 (radial 3 onglets valide PIE ; BP_QuickUseComponent cree, quickslots migres hors de MagicComponent, a valider en jeu) ; fiches UI_Radial_Main, PlayerController, MagicComponent, SaveGame, UI_QuickslotIcon mises a jour, BP_QuickUseComponent creee
- MAJ 19/12/2026 : SYS-Items + UI-Inventory VALIDE PIE (DT_Item, DT_EnemyDrops, AddItem / refill, BP_ItemDrop, page Objets) ; fiches BP_InventoryComponent, BP_ItemDrop, UI_Pg_Items creees / mises a jour
- MAJ 20/12/2026 : SYS-Consumables livre (compile, coeur valide Nico) ; fiches BP_QuickUseComponent, UI_QuickslotIcon, BP_SoM_HeroCharacter mises a jour ; Decisions.md (CONSOMMABLES), Items_Design.md
- MAJ 20/12/2026 : SYS-StatusEffects LIVRE (compile + PIE auto) ; fiche BP_StatusEffectComponent creee ; Design_Auto_20261220.md + Zones_C2a_Plans.md ajoutes ; Kid Goblin importe
- MAJ 21/12/2026 : MAP-MeshTerrainTest (carte de test Mesh Terrain + PCG + chemin, valide a l'oeil) ; Docs/Architecture/MeshTerrain_PCG.md cree ; Decisions.md, Dettes.md, Regles_BP.md, Roadmap mis a jour ; 5 plugins experimentaux actives
- MAJ 21/12/2026 : MAP-VillageExit-Habillage (copie habillee du greybox C2a : sols herbe / terre, lisiere, tas de props, arche du raccourci 1 ; valide a l'oeil) ; MeshTerrain_PCG.md (variante greybox), Decisions.md, Dettes.md, Regles_BP.md, Roadmap mis a jour
- MAJ 21/12/2026 : MAP-VillageExit-Test (collisions des props, murs gris invisibles, navmesh, rampe a 23 degres, coupures de poursuite par zone sur L_C2a_VillageExit_Habille ; valide en jeu par Nico le 22/12/2026) ; MeshTerrain_PCG.md, Decisions.md, Dettes.md, Regles_BP.md, Roadmap mis a jour
- MAJ 22/12/2026 : MAP-VillageExit-Plaine (habillage aere de la copie C2a, montagne de Gnome a l'horizon ; teste par Nico)
- MAJ 22/12/2026 : XP d'arme validee en jeu, save differee (BP_WeaponProgressComponent.FlushSave), bouton "Charger la derniere sauvegarde" (UI_Pg_Settings)
- MAJ 22/12/2026 : SYS-WeaponXP (BP_WeaponProgressComponent, DT_WeaponXP / DT_WeaponXPMult) et SYS-ZoneLevel (DT_ZoneLevels, Outils/zone_level.py) ; Journal, Roadmap, Carte_Architecture, Decisions, fiches Blueprints mis a jour

- MAJ 22/12/2026 : ART-Fontaines VALIDE (fontaines corrompue / sacree, M_Fontaine, transition 2,5 s dans BP_Fountain_Actor) ; Journal, Roadmap, fiches BP
- MAJ 22/12/2026 : SYS-LevelUp (BP_ProgressionComponent, DT_HeroLevel), SYS-FountainTravel (DT_Fountains, UI_FountainTravel), reste SYS-ZoneLevel, menu "Personnage" -- VALIDES ; Journal, Roadmap, Carte_Architecture, Decisions, fiches Blueprints mis a jour
- MAJ 22/12/2026 : SYS-WeaponData (DT_Weapons source unique du visuel et de la boite de frappe) -- VALIDE ; Journal, Roadmap, Carte_Architecture, Decisions, Dettes, fiches Blueprints mis a jour

- MAJ 24/12/2026 : SYS-Consumables termine (valide Nico)

- MAJ 24/12/2026 : MAP-Mantis VALIDE (L_C2a_VillageExit canonique, BP_CollapseFloor, verrous de boss sur fontaine / porte / pickup, sauvegarde des la nouvelle partie) ; Journal, Zones_C2, Roadmap, Decisions, Dettes, fiches Blueprints mis a jour
- MAJ 24/12/2026 : ENEMY-MiniBoss VALIDE (BP_Enemy_GrandLapyn, DT_Prog_GrandLapyn, Mat_CrocVenimeux) ; Journal, Roadmap, Decisions, Dettes, design et fiches mis a jour
- MAJ 24/12/2026 : MAP-Mountain DESIGN (pied des monts) : Architecture/Zones_C2b_Plans.md + Zones_C2b_Plan.svg ajoutes ; SYS-Equipment a designer (Roadmap)
- MAJ 25/12/2026 : MAP-Mountain greybox de test v1 (L_C2b_Greybox) + SYS-ShortcutLift (BP_Shortcut_Lift)
- MAJ 25/12/2026 : MAP-VillageGnome greybox valide (L_C2_Region) ; Architecture/Continent_Sud_Plan.md + .svg + .png ajoutes ; niveau max 25
- MAJ 25/12/2026 : ENEMY-Mountain + L_C2_Region (Outils/fusion_c2.py) ; fiche Blueprints/BP_Enemy_Mountain.md
- MAJ 26/12/2026 : MAP-Acte1 monde continu (L_Monde_Acte1) ; Architecture/Acte1_Sortie_Plan.md, Acte1_Assemblage.md, Acte1_Monde_v2.svg, C2b_Redesign.md ajoutes
- MAJ 31/12/2026 : MAP-Mines, greybox du puits (Outils/greybox_puits.py, L_Test_Puits) -- partiel
- MAJ 26/12/2026 : ENEMY-Acte1 ; Architecture/Forge_Acte1_Proposition.md et Blueprints/BP_Boss_Acte1.md ajoutes
- MAJ 27/12/2026 : souterrains organiques dans L_Monde_Acte1 ; Architecture/Souterrains_v2_Plan.svg ajoute
- MAJ 27/12/2026 : salle de la Mante et sortie vers C2b organiques (Outils/organique_mante, sortie_mante, habillage_sortie_mante, reposer_props)
- MAJ 27/12/2026 : niveau max 25 verifie, Essence et niveaux ennemis de l'acte 1 reequilibres
