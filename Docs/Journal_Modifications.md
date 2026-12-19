# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- SESSION-ArmesMana (progression des armes) -- DESIGN

#### Progression -- DESIGN valide Nico
- 9 niveaux, carac a chaque niveau, passive au choix (2-3) aux niveaux pairs ; forge = niveau+1 (narration + composants)
- C2 : 5 armes (epee, hache, arc, fouet, javelot), plafond niveau 3 (Boss1 -> 1->2, Boss2 -> 2->3) ; fouet en coffre zone 4, javelot en coffre zone 5
- XP = formule magie (9 - niveau % par coup) ; materiaux : lot commun, rares de mobs jusqu'au niveau 6, sanctuaires de deite pour 7-9
- Docs : Weapons_Progression.md section 5, Zones_C2.md, Decisions.md, Roadmap, Index

#### Dettes restantes
- Liste complete des 7-10 armes -> session dediee ; noms/quantites de materiaux -> SESSION-Economie

#### Etat final
SESSION-ArmesMana terminee ; design restant : DESIGN-Items, SESSION-Economie, SESSION-LoreDeites.

### 19/12/2026 -- SESSION-ZonesA1 (design des 6 zones C2) -- DESIGN

#### Zones et fontaines -- DESIGN valide Nico
- 6 zones : C2a (sortie du village, fosse/couloir, arene Mante), C2b (pied des monts, mines, arene Boss2) ; hub village des Gnomes (forge) entre mines et arene Boss2
- Fontaines de zone F1-F5 + fontaine d'arene qui apparait apres la victoire du boss
- Hache en zone 2 ; arc pose a cote de la forge pour les tests (provenance reelle = lore)
- Detail : Docs/Architecture/Zones_C2.md ; decision dans Decisions.md

#### Eveil d'Ombre -- DESIGN
- Etape 1 : mort face au Boss2, ramene par la Corruption ; etape 2 (C3) : temple intermediaire d'Ombre sur l'ilot du trajet bateau village du sable <-> village de la Lune
- Lore, Roadmap et Index mis a jour

#### Etat final
SESSION-ZonesA1 terminee ; prochain : greybox MAP-VillageExit apres SYS-FixSaveFontaines, puis SESSION-ArmesMana.

### 19/12/2026 -- INFRA-EconomieTokens (reduction de la consommation Claude) -- APPLIQUE, a valider a l'usage

#### Configuration Claude Code -- APPLIQUE
- `.claude/settings.json` : model opusplan (Opus en mode plan, Sonnet en execution), effortLevel medium, sous-agents Haiku (CLAUDE_CODE_SUBAGENT_MODEL)
- Plugins blender-agent-skills et mattpocock-skills desactives par defaut ; session art = `Outils/claude_art.bat` (`--settings .claude/settings.art.json`)
- Connecteurs claude.ai coupes (disableClaudeAiConnectors) ; ~20 skills hors sujet en off (skillOverrides)
- MCP mort unrealclaude retire (`.mcp.json` supprime, settings nettoyes)

#### Contexte de demarrage -- APPLIQUE
- CLAUDE.md 24 Ko -> ~4 Ko : carte -> `Docs/Architecture/Carte_Architecture.md`, regles transverses -> `Docs/Architecture/Regles_BP.md`, dettes -> `Docs/Dettes.md`, jalons -> Roadmap seulement, maintenance doc + snapshots BP -> som-commit-protocol
- Journal limite a 3 entrees ; journal d'ART_Pipeline_Session limite a 5 lignes (archive `Docs/Archives/ART_Pipeline_Session_Journal_2026-12.md`)
- Skills som-* versionnes dans `.claude/skills/` (synchro claude.ai coupee pour ce projet via settings.local.json) ; `Docs/Skills/` supprime ; session-start ne relit plus CLAUDE.md et lit seulement l'entree du haut du Journal ; jalon-design lit Decisions.md par section
- Tout le travail passe par Claude Code (claude.ai ne relit plus le repo)

#### Etat final
Demarrage de session estime de ~30k a moins de 8k tokens ; a mesurer avec /context a la prochaine session.
