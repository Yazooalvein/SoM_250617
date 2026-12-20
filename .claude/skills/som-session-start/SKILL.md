---
name: som-session-start
description: "Protocole de demarrage de session Shadow of Mana (SoM). Declencher des que Nico dit \"on travaille sur SoM\", \"on reprend\", \"reprends le projet SoM\" ou equivalent. Lectures minimales et resume court."
---

# SoM -- Demarrage de session (version economie de tokens, 19/12/2026)

## Etape 1 -- Lectures minimales

CLAUDE.md est **deja charge** par Claude Code : ne pas le relire.

1. `git status -sb` (une ligne d'etat ; `git fetch` seulement si Nico travaille sur une autre machine)
2. Entree du haut du Journal seulement :
   `awk '/^### /{n++} n==1' Docs/Journal_Modifications.md`
3. Rien d'autre tant que Nico n'a pas dit sur quoi on travaille. Ensuite, selon la table "A lire quand" de CLAUDE.md :
   - BP : `Docs/Architecture/Carte_Architecture.md` + `Docs/Architecture/Regles_BP.md` + fiche `Docs/Blueprints/[BP].md`
     (fiche absente ou PERIME dans INDEX.md -> la regenerer depuis le graphe reel, editeur ouvert)
   - Art : `Docs/Architecture/ART_Pipeline.md` + les 5 lignes du tableau Journal de `ART_Pipeline_Session.md`
   - Choix de jalon : `Docs/Dettes.md` + section du cycle en cours de `Docs/Roadmap_Gameplay.md`

Lire par section (grep, awk, offset/limit) plutot que des fichiers entiers.

## Etape 2 -- Resume (5 lignes maximum)

```
**SoM -- [date]** | dernier jalon : [jalon, date] | en cours : [jalon ou aucun]
Prochaine etape proposee : [1 ligne, d'apres la section Etat de CLAUDE.md]
Pret. Que fait-on aujourd'hui ?
```

Pas de recapitulatif des dettes ni de l'architecture : Nico connait le projet.

## Etape 3 -- Suite

Les regles de modification Blueprint et de commit sont dans CLAUDE.md (deja charge). Proposer `/clear` quand on change de sujet.
Jalon de CODE annonce -> skill **som-jalon-design** ; fin de session / commit -> skill **som-commit-protocol**.
