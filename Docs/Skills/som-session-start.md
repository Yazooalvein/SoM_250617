---
name: som-session-start
description: "Protocole obligatoire de demarrage de session pour le projet Shadow of Mana (SoM).   Declencheur IMMEDIAT des que Nico dit \"on travaille sur SoM\", \"lis le CLAUDE.md\",   \"reprends le projet SoM\", ou toute formulation equivalente indiquant le debut d'une   session de travail sur ce projet. Ce skill definit exactement quels fichiers lire,   dans quel ordre, et quel resume produire. Ne jamais demarrer une session SoM sans   avoir suivi ce protocole."
---

# SoM -- Protocole de demarrage de session

## Etape 1 -- Lecture obligatoire des fichiers de contexte

Lire dans cet ordre exact -- claude.ai : via `github:get_file_contents` (owner: Yazooalvein, repo: SoM_250617, branch: main) ;
Claude Code : dans le clone local, apres `git fetch` + `git status` :

1. `CLAUDE.md` -- contexte global, architecture, jalons, regles critiques
2. `Docs/Journal_Modifications.md` -- historique des sessions, derniers changements
3. Si la session touche un BP specifique : lire `Docs/Blueprints/[BP].md`
   Si la fiche est absente ou marquee PERIME dans INDEX.md -> la regenerer depuis le graphe reel
   (Claude Code, MCP UE5.9, editeur ouvert) avant de continuer.
4. Session Claude Code pipeline art : lire aussi `Docs/Architecture/ART_Pipeline_Session.md`

Ces lectures sont **non negociables**. Ne jamais supposer que le contexte en memoire
est suffisant -- toujours relire les fichiers frais (GitHub ou clone local a jour).

## Etape 2 -- Resume structure a produire

Apres lecture, produire un resume court et actionnable :

```
## Etat du projet SoM -- [date du journal]

**Dernier jalon complete :** [jalon + date + statut PIE]
**Dettes actives (C1 prioritaires) :** [liste courte]
**Prochain jalon recommande :** [jalon suivant selon CLAUDE.md]

---
Pret. Que fait-on aujourd'hui ?
```

Rester court. Pas de recapitulatif exhaustif -- Nico connait le projet.

## Etape 3 -- Verification des regles critiques

Avant toute action, avoir en tete ces regles (issues de CLAUDE.md) :

- **Ne jamais committer sans confirmation explicite de Nico.**
- **claude.ai : toujours recuperer le SHA avant d'ecrire** (`get_file_contents` du fichier cible).
- **Blueprints (depuis 15/12/2026) : Claude Code modifie, Nico valide.** Via le MCP officiel UE5.9
  (serveur `unreal59`, editeur ouvert) : lire le graphe reel, presenter le changement AVANT de l'appliquer,
  compiler, tester en PIE + logs ; Nico valide en jeu avant tout commit. AnimBlueprints : essai sur copie d'abord.
- **claude.ai n'a pas acces a l'editeur** : il raisonne sur les fiches `Docs/Blueprints/` et prepare le design ;
  l'implementation Blueprint se fait dans une session Claude Code.
- L'agent UnrealClaude est RETIRE (15/12/2026) -- ne plus le mentionner ni demander d'audit agent.

## Etape 4 -- Si Nico annonce un nouveau jalon technique

Si la session va demarrer un nouveau jalon de CODE (pas design pur), declencher
immediatement le skill **`som-jalon-design`** AVANT de proposer du code.

Signes qu'un jalon technique demarre :
- "on attaque [NomJalon]"
- "on fait [NomJalon]"
- "prochaine etape c'est [NomJalon]"
- "go" apres un recapitulatif de session qui annonce un jalon

Signes qu'on est en session design (pas besoin de som-jalon-design) :
- "on reflechit a...", "session design", "on parle de..."

## Rappel des fichiers a maintenir en fin de session

Voir le skill `som-commit-protocol` pour le protocole complet.
Fichiers concernes : `CLAUDE.md`, `Docs/Journal_Modifications.md`,
`Docs/Architecture/Decisions.md`, `Docs/Architecture/[Systeme].md` selon ce qui a change,
`Docs/Project_Architecture_Index.md` si un jalon change de statut.