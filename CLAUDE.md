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

- **ART 31/12** : tenue du heros par pieces (SK_Hero "Tenue2", PAS teste en PIE) ; PNJ V2 (Pretresse, Forgeron, Artificier) REFUSES, non branches, persos secondaires -> lire "Erreurs a ne pas refaire" (ART_Pipeline.md) avant tout perso
- **Dernier jalon** : ANIM-Cinematiques (30/12, valide Nico) : heros "tenue", scenes du Gardien / chute / purification, nouveau dash. Detail : Docs/Journal_Modifications.md. CYCLE 1 COMPLET.
- **ENEMY-Acte1 (26/12)** : mobs en C3-C4b, tables 1-25 par ennemi (Outils/tables_mobs.py), boss Gardien / Fauve / Artificier ; PIE auto OK, PAS teste en jeu par Nico (commite a sa demande)
- **Niveaux / Essence (27/12)** : montee 1-25 OK en PIE auto ; Essence x1.7 des le niveau 9, C3 12-14, C4b 17-19, Fauve 17, Artificier 20 ; rythme PAS teste en jeu
- **ART-V2** : `/Game/Art/_V2/` cohabite avec les V1 ; armes N2 = niveau 2 forge
- **COMBAT-HitFeel (28/12)** : 1a-1c valides ; 1d commite NON valide, animations de combat en pause ; lot 2 Corruption + nacelle R3 : PIE auto, a tester
- **Recit lot 3 (28/12)** : fee, forgeron, cinematiques chute de la fontaine (validee) et purification apres la Mante, endurance (10 / 20, regle DS), coup parfait = recharge + arme en surbrillance. LOT 3 CLOS (forge Garcon Loup en dette)
- **Jalon en cours** : MAP-Acte1 -- monde continu `/Game/Maps/L_Monde_Acte1` (26/12, Outils/continent.py ; verifie par script, pas teste en jeu) ; sources organiques dans Content/Maps/Test ; souterrains organiques integres le 27/12 (pas testes par Nico) ; C4a reduit au belvedere le 27/12 (valide Nico) ; salle de la Mante + sortie vers C2b en organique (27/12, valide Nico pour le moment) ; SYS-Equipment a designer. CYCLE 2 : Docs/Roadmap_Gameplay.md.
- **Prochaine session** :
  1. Test Nico en PIE : chutes (seuils 5 / 12 m), cages des ascenseurs, purification apres la Mante, eveil / dash d'ombre, nacelle R3, souterrains, C4a, boss ENEMY-Acte1, niveaux, dash aerien a la manette
  2. Jalon armes arc / fouet / javelot ; matiere de falaise (aspect briques) et pentes de la sortie de montagne
  3. Session design : biomes, textures, lumiere ; puis animations du heros (ANIM-Pass1-Hero), COMBAT-ArmesTuning
- **Art a suivre** : ART-Nuit (21/12) mis de cote : props repris un par un en ART-PropsPass (fin C3), reste dans Dettes.md ; musique : maquettes ACE-Step evaluees (20/12), leitmotif a tester (MUS-) ; retour de Nico sur les fiches d'animation, Kid Goblin, baton + animations de la Pretresse ; BP / ABP ennemis -> ENEMY-Mountain, ENEMY-Boss2
- **Reprise** : Loup alpha (manivelle) ; raison de l'absence de la Pretresse au boss de la grotte ; C2a a terme zone en caverne ; EssenceMana-Full de cote

*Derniere mise a jour : 31/12/2026 (tenue par pieces, essai PNJ V2)*
