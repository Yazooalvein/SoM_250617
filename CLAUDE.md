# CLAUDE.md -- Shadow of Mana / Contexte IA

Charge automatiquement par Claude Code a chaque session : le garder COURT (< 6 Ko). Le detail se lit a la demande (table "A lire quand").

## Projet
- **Shadow of Mana (SoM)** : ARPG Blueprint Only, inspire Secret of Mana + Dark Souls -- dev solo Nico (GitHub Yazooalvein, repo SoM_250617)
- **Moteur** : Unreal Engine 5.9 (migre le 15/12/2026 ; sauvegarde 5.7 : D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15 ; asset sauve en 5.9 = illisible en 5.7)

## Setup
- **MCP officiel UE5.9** : serveur `unreal59` (http://127.0.0.1:8000/mcp), joignable seulement editeur ouvert ; Python editeur actif
- **Pipeline art** : Blender 5.3.1 sans fenetre (blender-agent-skills) + ComfyUI portable / TRELLIS.2 dans C:\AI\ComfyUI\ -- session art = lancer `Outils/claude_art.bat` (active les skills Blender)
- **Tout le travail passe par Claude Code** (depuis 19/12/2026) : planification, BP, art, docs, commits. claude.ai ne relit plus le repo.
- **Economie de tokens** (plan Pro) : opusplan (Opus en mode plan, Sonnet en execution), effort medium, sous-agents Haiku ; lire un graphe par fonction (scope), filtrer les logs ; /clear entre sujets

## Regles de modification Blueprint -- Claude modifie, Nico valide
1. Lire avant d'ecrire : le graphe reel (BlueprintDslToolset.Read) fait foi, pas la fiche Docs/Blueprints/
2. Presenter le changement (DSL ou description noeud par noeud) AVANT de l'appliquer
3. Edit cible de preference a Write ; rester dans le perimetre du jalon
4. Apres modification : CompileBlueprint, puis test PIE + lecture des logs quand le comportement change
5. Nico valide en jeu ; commit seulement apres son accord explicite
6. AnimBlueprints : tester d'abord sur une copie de l'asset avant de toucher l'original
7. Le MCP n'est joignable que si l'editeur UE5.9 est ouvert sur le projet

## Conventions imperatives
- `SetStatValue(StatName, Value)` = UNIQUE point de modification des stats ; `GetStatValue(StatName)` = UNIQUE point de lecture ; `OnStatChanged` = dispatcher
- `BP_SoM_GameMode` : Player Controller Class = BP_SoM_PlayerController
- Inputs : source unique Content/Input/InputActions/
- Jalons : prefixes COMBAT- MAGIC- SYS- ENEMY- MAP- HUD- ANIM- DESIGN- ART- MUS- SESSION- NAR- FORGE- AUDIO- UI- QA- BUILD- ; cycles jouables C1..C4

## A lire quand

| Situation | Lire |
|---|---|
| Debut de session | skill som-session-start (entree du haut du Journal seulement) |
| Edition d'un BP | `Docs/Architecture/Carte_Architecture.md` + `Docs/Architecture/Regles_BP.md` + fiche `Docs/Blueprints/[BP].md` |
| Detail d'un systeme | `Docs/Architecture/Systemes_Reference.md` (puis le fichier d'archi du systeme) |
| Nouveau jalon de code | skill som-jalon-design |
| Design de niveau / MAP | `Docs/Architecture/Level_Design_DS.md` + `Docs/Architecture/Zones_C2.md` |
| Habillage (terrain, props, chemin) | `Docs/Architecture/MeshTerrain_PCG.md` |
| Choix du prochain jalon | `Docs/Dettes.md` + `Docs/Roadmap_Gameplay.md` (section du cycle en cours) |
| Session art | `Docs/Architecture/ART_Pipeline.md` + entree du haut de `ART_Pipeline_Session.md` |
| Fin de jalon / doc / commit | skill som-commit-protocol (fichiers a maintenir, snapshots BP) |

## Etat

- **Dernier jalon** : MAP-VillageExit-Test (21/12/2026 ; sur L_C2a_VillageExit_Habille : props solides, murs gris invisibles, navmesh, rampe a 23 degres, 2 coupures de poursuite par zone A / B / C ; chemins verifies par script ; VALIDE EN JEU par Nico le 22/12 ; methode : MeshTerrain_PCG.md) ; avant lui MAP-VillageExit-Habillage (21/12/2026 ; copie L_C2a_VillageExit_Habille du greybox C2a : sols herbe / terre, lisiere, tas de props, arche du raccourci 1 ; valide a l'oeil, PIE non teste ; methode : MeshTerrain_PCG.md) ; avant lui MAP-MeshTerrainTest (21/12/2026 ; carte de test L_Test_MeshTerrain : Mesh Terrain + PCG + chemin en terre, valide a l'oeil par Nico, PIE non teste ; methode dans Docs/Architecture/MeshTerrain_PCG.md ; 5 plugins experimentaux actives) ; avant lui ART-Nuit (21/12 ; props, armes, 3 mobs, sols ; cartes de test a valider en jeu), SYS-EssenceDrop (21/12, VALIDE EN JEU), MAP-VillageExit greybox + SYS-ShortcutLadder (20/12, A VALIDER EN JEU). Detail : Docs/Journal_Modifications.md ; historique : Docs/Roadmap_Gameplay.md. CYCLE 1 COMPLET (16/12/2026).
- **Jalon en cours** : aucun. CYCLE 2 planifie le 17/12/2026 : C2a Sortie du village (2 zones + Boss1) puis C2b Montagne de Gnome (2 zones + Boss2, forge, arc) -- plan en 6 phases : Docs/Roadmap_Gameplay.md, section CYCLE 2. INFRA-EconomieTokens applique le 19/12/2026, a valider a l'usage.
- **Prochaine session** :
  1. **Phase 0 design TERMINEE (19/12/2026)** : Zones_C2.md, Weapons_Progression.md, Items_Design.md, Economy_Drops.md (section 10, calibrage), Magic_Progression.md (deites). Cadre de level design pose (Level_Design_DS.md) ; avant le greybox MAP-VillageExit : SESSION-ZonesA2 (plans de boucle zones 1-3), SYS-FountainTravel (limite a la region ; doit aussi recharger la save a l'entree de carte, voir Dettes.md) ; SYS-Shortcuts fait (20/12)
  2. En parallele, Phase 1 (som-jalon-design avant chaque jalon ; fiches pretes dans Docs/Architecture/Design_Auto_20261220.md) : ANIM-Pass1-Tech, SYS-WeaponXP, SYS-FountainTravel ; plans de boucle des zones : Zones_C2a_Plans.md
  3. Animations du heros : source ou outil pilotable par Claude (pistes Kimodo / HY-Motion, Mixamo) -> ANIM-Pass1-Hero (Phase 4) ; COMBAT-ArmesTuning toujours apres
- **Art a suivre** : ART-Nuit fait le 21/12 (props C2, armes, Chobin Hood / Lullabud / Jewel Eater, sols ; cartes L_Test_Props_C2 + Bestiaire zones 7-9 a valider en jeu ; corrections : Dettes.md ART-Nuit) ; musique : maquettes ACE-Step evaluees (20/12), leitmotif a tester (MUS-) ; retour de Nico sur les fiches d'animation du bestiaire, Kid Goblin, baton + animations de la Pretresse ; BP / ABP ennemis -> ENEMY-Mountain, ENEMY-Boss2
- **Plus tard** : SYS-ZoneLevel (niveau des ennemis par zone)

*Derniere mise a jour : 22/12/2026 (MAP-VillageExit-Test valide en jeu)*
