# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 17/12/2026 -- ENEMY-Types (attaques specifiques des mobs + vrai vol de Dardelle) -- VALIDE PIE (Nico)

#### Systeme de patterns generalise (Option B validee par Nico)
- Renommes : BP_BossPatternComponent -> /Patterns/BP_EnemyPatternComponent, S_BossPattern -> S_EnemyPattern, BTTask_RunBossPattern -> /AI/BTTask_RunEnemyPattern, AN_BossEvent -> /Animations/AN_EnemyEvent, BPI_BossEvents -> /Patterns/BPI_EnemyEvents (redirecteurs corriges)
- BTTask_RunEnemyPattern : plus aucun cast vers BP_Enemy_Boss_Base ; pose le focus IA sur la cible ; rotation pendant l'attaque = PatternComp.SetAttackTurning (nouveau : AttackTurnRate -1 = inchange, 25 sur le composant du boss)
- BP_Enemy_Boss_Base : SetAttackTurning et AttackTurnRate retires (dans le composant)
- BT_Enemy_Patterns (copie de BT_Boss1) : aggro + BTService_CheckAggroDistance, RunEnemyPattern (face 60 deg) -> Wait 0.5, sinon MoveTo par pas de 0.8 s, retour au point d'apparition

#### Sporgnon -- nuage de spores
- Nouveau clip A_Sporgnon_Attack_Spores (48 i) + AM_Sporgnon_Spores (AN_EnemyEvent "Spores" f20)
- Patterns : Coup de tete 0-170 (cd 1.2), Spores 230-600 (cd 6) ; BP_SporeCloud : rayon 300, 4 s, tick 0.5 s, degats Attaque x 0.4 par tick, ApplyToTarget = point unique (futur Poison)

#### Dardelle -- dard tire + vrai vol
- Nouvel os stinger (re-rig) + clip A_Dardelle_Attack_Shoot (40 i) + AM_Dardelle_Shoot (AN_EnemyEvent "Shoot" f20) ; clips refaits sans vol stationnaire (HOVER 0)
- Patterns : Piqure 0-200 (cd 1.4), Dard 250-1000 (cd 5) ; BP_EnemyProjectile_Homing (copie generique de l'eclat du Boss1, tete chercheuse 0.6 s, degats Attaque x 0.8) ; os stinger masque au tir, repousse en 1.5 s
- BP_FlyingComponent : mode Flying + contrainte de plan horizontal, altitude = sol (rayon) + 80 + demi-capsule ; capsule 40/45 ; Dardelle fait face a sa cible (rotation par controleur) ; mort = Land -> chute au sol

#### PIE (Claude, sans joueur)
- Sporgnon : nuage pose a distance (degats 2/tick au niveau 1), puis coups de tete au contact
- Dardelle : vole a 125 cm (mode Flying), tire le dard a 650 cm (projectile, os masque puis visible), se rapproche et pique ; a la mort passe en chute et touche le sol
- Boss1 (L_Boss1Test) : Bond / Fauche joues, rotation 25 pendant les patterns et 120 hors attaque -> pas de regression
- Tous les BP ennemis compilent ; aucune erreur Blueprint au runtime

#### Bugs resolus
- RenameGraph HandleBossEvent -> HandleEnemyEvent sur l'interface : l'evenement de Boss1 devenait orphelin (Missing Event) -> renommage annule (dette)
- Reimport d'un SK existant (Interchange) : les nouveaux clips ne sont pas importes -> FBX complet importe dans un dossier temporaire puis consolidate_assets + rename (references des montages et de l'ABP conservees) ; piege note dans ART_Pipeline.md
- Dardelle invisible et Sporgnon qui disparait pendant les Spores (signale par Nico) : premier essai par import "animations seules" (FBXIT_ANIMATION) -> os root a l'echelle 1 au lieu de 100, mesh 100 fois trop petit ; clips reimportes avec le mesh, echelle 100 verifiee sur les 12 clips

#### Dettes restantes
- Renommer HandleBossEvent -> HandleEnemyEvent (recreer les evenements des 3 implementeurs) -> nettoyage opportuniste
- BP_Boss1_Shard a migrer vers BP_EnemyProjectile_Homing -> nettoyage opportuniste
- Focus IA garde sur le heros apres perte d'aggro (ClearFocus dans BTService_CheckAggroDistance) -> nettoyage opportuniste
- Placeholders : nuage = sphere translucide, dard = cone ; pas de VFX ni de son -> C2

#### Etat final
Sporgnon et Dardelle ont chacun deux attaques (contact + distance), Dardelle vole vraiment ; valide en jeu par Nico dans L_MobsTest.
