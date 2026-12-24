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
- Action contextuelle = BPI_Interactable (GetInteractPrompt + Interact), jamais d'invite propre a un acteur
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

- **Dernier jalon** : ENEMY-MiniBoss (24/12, valide : Grand Lapyn en haut de map, Croc venimeux) ; MAP-Mantis (carte = L_C2a_VillageExit), SYS-Consumables, SYS-TalentTree, FORGE-Draft, UI-InteractPrompt, ART-V2. Detail : Docs/Journal_Modifications.md. CYCLE 1 COMPLET.
- **ART-V2** : `/Game/Art/_V2/` cohabite avec les V1 (V1 intact, V2 cataclysme) ; armes N2 = niveau 2 forge
- **Jalon en cours** : MAP-Mountain. Greybox de test L_C2b_Greybox (Outils/greybox_c2b.py, ascenseurs BP_Shortcut_Lift) : premier draft valide 25/12 ; a affiner (props, barrieres de station) puis integrer a la carte C2 globale. SYS-Equipment a designer. CYCLE 2 planifie le 17/12/2026 : C2a Sortie du village (2 zones + Boss1) puis C2b Montagne de Gnome (2 zones + Boss2, forge, arc) -- plan en 6 phases : Docs/Roadmap_Gameplay.md, section CYCLE 2. INFRA-EconomieTokens applique le 19/12/2026, a valider a l'usage.
- **Prochaine session** :
  1. **Phase 0 design TERMINEE (19/12/2026)** : Zones_C2.md, Weapons_Progression.md, Items_Design.md, Economy_Drops.md (section 10, calibrage), Magic_Progression.md (deites). Cadre de level design pose (Level_Design_DS.md) ; SESSION-ZonesA2 (plans de boucle zones 1-3)
  2. En parallele, Phase 1 (som-jalon-design avant chaque jalon ; fiches pretes dans Docs/Architecture/Design_Auto_20261220.md) ; plans de boucle des zones : Zones_C2a_Plans.md
  3. Animations du heros : source ou outil pilotable par Claude (pistes Kimodo / HY-Motion, Mixamo) -> ANIM-Pass1-Hero (Phase 4) ; COMBAT-ArmesTuning toujours apres
- **Art a suivre** : ART-Nuit (21/12) mis de cote : props repris un par un en ART-PropsPass (fin C3), reste dans Dettes.md ; musique : maquettes ACE-Step evaluees (20/12), leitmotif a tester (MUS-) ; retour de Nico sur les fiches d'animation du bestiaire, Kid Goblin, baton + animations de la Pretresse ; BP / ABP ennemis -> ENEMY-Mountain, ENEMY-Boss2
- **Reprise** : C2b : loups / blobs / taupes jouables (ENEMY-Mountain, design a presenter) ; raison de l'absence de la Pretresse au boss de la grotte ; C2a a terme zone en caverne + cinematique d'effondrement ; EssenceMana-Full de cote

*Derniere mise a jour : 25/12/2026 (greybox C2b v1 + ascenseurs)*
