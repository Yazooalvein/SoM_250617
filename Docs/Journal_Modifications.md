# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 17/12/2026 -- Planification C2 (session claude.ai) -- DESIGN

#### Structure du cycle -- DESIGN (valide par Nico)
- C2 = deux regions jouables enchainees : C2a Sortie du village (2 zones de mobs + arene Boss1 ; armes + radial) puis C2b Montagne de Gnome (2 zones + arene Boss2 ; magie + ennemis de la montagne)
- Deite de la montagne = Gnome ; ennemis de la montagne = loups sauvages (pas la Tribu Loup, reservee a l'Acte 2), taupes, blobs
- Forge des C2, cote montagne (C2b) : gestion des armes, arbres de talents d'armes, consommables ; arc (COMBAT-BowPOC) en C2b avec la forge
- Montee de niveau confirmee : depense d'Essence a la fontaine sur les 7 stats (SYS-LevelUp, C2a)
- Consommables utilisables en combat dans le radial ET dans les quickslots
- Menu pause + inventaire/objets poses des la Phase 1
- Animations du heros : source non choisie (Nico cherche un outil ou plugin pilotable par Claude) -> ANIM-Pass1 scinde en ANIM-Pass1-Tech (Phase 1) et ANIM-Pass1-Hero (Phase 4), COMBAT-ArmesTuning apres

#### Decisions d'architecture -- DESIGN
- SYS-TalentTree generique : un seul systeme d'arbre (donnees + composant + widget) pour les armes et la magie
- Emplacement generique sort-ou-objet pour radial et quickslots (aujourd'hui MagicComponent.Quickslots = sorts seuls) -> a trancher en som-jalon-design de SYS-Consumables
- Menu pause = inventaire, equipement, stats, options ; les depenses (niveau, talents, forge) restent aux fontaines / forgeron (decision du 05/06/2026 precisee, pas annulee)
- XP des armes comptee des C2a (SYS-WeaponXP), exploitee par la forge en C2b

#### Reports
- MAGIC-Luna -> C3 ; UI-FountainMenu-Polish -> C4 ; COMBAT-WeaponSwitching fusionne dans COMBAT-BowPOC ; ANIM-DeathMontage fusionne dans ANIM-Pass1-Tech ; ART-Enemies absorbe (mobs faits, Boss2 dans ENEMY-Boss2)

#### Etat final
Plan C2 en 6 phases dans Roadmap_Gameplay.md (C2a / C2b) ; prochain : SESSION-ZonesA1 (design) et Phase 1 cote Claude Code en parallele.
