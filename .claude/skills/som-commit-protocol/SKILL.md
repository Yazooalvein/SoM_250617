---
name: som-commit-protocol
description: "Protocole obligatoire pour toute ecriture, mise a jour ou commit sur le repo du projet Shadow of Mana (SoM). Declencher des que Nico dit 'mets a jour la doc', 'committe', 'note ca dans le journal', 'mets a jour CLAUDE.md', ou demande toute modification d'un fichier du repo SoM_250617. Ce skill definit l'ordre exact des operations, le format des entrees de journal, et les verifications a faire avant chaque ecriture. Ne jamais ecrire sur le repo sans avoir suivi ce protocole."
---

# SoM -- Protocole de commit et mise a jour documentaire

## Regle fondamentale

Ne jamais committer ni pousser (git local ou GitHub) sans confirmation explicite de Nico dans le chat.
Preparer et modifier des fichiers locaux est permis ; le commit et le push attendent la confirmation.
Les confirmations valides sont des formulations comme :
- "mets a jour la doc"
- "committe"
- "note ca dans le journal"
- "pousse ca"

Une discussion sur ce qui *pourrait* etre commite n'est pas une confirmation.

---

## Mode Claude Code (repo local) -- seul mode depuis le 19/12/2026

Claude Code travaille directement dans le clone local `C:\Users\nmarc\Documents\Unreal Projects\SoM_250617`. Les modifications Blueprint (.uasset, faites par Claude via le MCP UE5.9 ou par Nico) et les docs sont dans le meme working tree : plus de push separe cote dev.

### 1. Etat du repo
- `git fetch` puis `git status` : signaler si la branche est en retard sur origin/main (dans ce cas, `git pull --rebase` avant toute ecriture).
- Lister les fichiers modifies en deux groupes : contenu Unreal (`Content/`, .uasset, .umap, assets `Art/`) et documentation (`Docs/`, CLAUDE.md).
- Demander a Nico si l'editeur UE a bien tout sauvegarde avant de committer des .uasset.
- Blueprints modifies par Claude : compiles sans erreur et valides en jeu par Nico avant le commit ; fiche `Docs/Blueprints/[BP].md` regeneree depuis le graphe reel en fin de jalon.

### 2. Mettre a jour les docs localement
Appliquer les regles des sections ci-dessous (fichiers a mettre a jour, format de journal, CLAUDE.md, regle de coherence).

### 3. Commits (apres confirmation explicite)
- Commit 1, s'il y a du contenu : `git add` des fichiers de contenu uniquement, message `feat: [jalon] - [resume light]` ou `content: [resume]`.
- Commit 2, la doc : `git add` des fichiers doc uniquement, message au format `doc: [fichier] - [description courte]` (plusieurs fichiers : `doc: session JJ/MM/AAAA - [jalon]`).
- Jamais de `git add .` aveugle : verifier qu'aucun fichier genere, temporaire ou volumineux (Saved/, Intermediate/, DerivedDataCache/, .blend hors pilote) ne part dans le commit.

### 4. Push
`git push` seulement apres confirmation ("pousse ca", "committe et pousse"). Puis `git status` doit etre propre et a jour avec origin/main.

---

## Format des messages de commit

```
doc: [fichier] - [description courte]
```

Exemples :
```
doc: Journal_Modifications.md - session 25/05/2026 C1-RadialMagie
doc: CLAUDE.md - jalons et dettes mis a jour
doc: Decisions.md - ajout decision architecture BPI_Saveable
```

---

## Quels fichiers mettre a jour et quand

| Fichier | Mettre a jour si... |
|---|---|
| `CLAUDE.md` | Section Etat (dernier jalon, jalon en cours, prochaine session) ; regle ou convention imperative nouvelle. Rien d'autre : **garder < 6 Ko** |
| `Docs/Dettes.md` | Dette resolue (supprimer) ou nouvelle dette |
| `Docs/Architecture/Carte_Architecture.md` | Un systeme change (une ligne par systeme) |
| `Docs/Architecture/Regles_BP.md` | Nouveau gotcha DSL / Blueprint / Python transverse |
| `Docs/Journal_Modifications.md` | A chaque session productive |
| `Docs/Roadmap_Gameplay.md` | Un jalon change de statut ou un nouveau jalon est cree |
| `Docs/Architecture/Decisions.md` | Une decision importante est prise (abandon, choix archi, gotcha, nouveau pattern) |
| `Docs/Architecture/[Systeme].md` | L'architecture d'un systeme change ou est implementee |
| Fichiers systeme a surveiller | Stats_Progression (stats), Combat_StatusEffects (effets, Corruption), Economy_Drops (economie, drops), Weapons_Progression (armes), SaveSystem (save), Input_Architecture (inputs), RadialMenu_Architecture (radial) |
| `Docs/Lore_ShadowOfMana.md` | Le lore ou le cast change |
| `Docs/Architecture/Systemes_Reference.md` | Un systeme est valide ou un gotcha Blueprint est decouvert |
| `Docs/Project_Architecture_Index.md` | Un jalon change de statut ou un nouveau fichier doc est cree |
| `Docs/Architecture/ART_Pipeline_Session.md` | Un test du pipeline art passe ou echoue, une decision ou une question du pipeline evolue |
| `Docs/Architecture/ART_Pipeline.md` | Une convention d'export, une regle de routage ou un outil du pipeline change |
| `Docs/Blueprints/INDEX.md`       | Quand un snapshot BP est cree ou mis a jour |
| `Docs/Blueprints/[BP].md`        | Apres chaque jalon modifiant ce Blueprint   |

**Regle de coherence** : un jalon complete apparait dans `Journal_Modifications.md`, `Roadmap_Gameplay.md`
et `Project_Architecture_Index.md`, et devient le "Dernier jalon" de la section Etat de `CLAUDE.md`, dans la meme session.

---

## Format d'une entree de journal

```markdown
### JJ/MM/AAAA -- [Nom du jalon ou description courte]

#### [Sous-systeme ou fonctionnalite] -- [statut : VALIDE PIE / PARTIEL / DESIGN]
- Point factuel 1
- Point factuel 2
- Bug resolu : [description courte + cause + fix]

#### Dettes restantes (si applicable)
- [dette] : [description courte] -> [jalon cible]

#### Etat final
[Une phrase resumant l'etat apres cette session]
```

**Regles de format :**
- Date : `JJ/MM/AAAA` (pas `YYYY-MM-DD`)
- Toujours mettre le statut PIE en titre de section quand applicable
- Bugs resolus : toujours noter cause + fix (precieux pour les sessions futures)
- Pas de prose -- bullet points factuels uniquement
- Nouvelle entree **en haut** de la section Entrees, pas en bas
- Garder **3 entrees** dans le journal ; deplacer les plus anciennes en tete de `Docs/Archives/Journal_Modifications_2025-2026.md`
- `ART_Pipeline_Session.md` : garder 5 lignes dans le tableau Journal ; le reste va dans `Docs/Archives/ART_Pipeline_Session_Journal_2026-12.md`

---

## Mise a jour de CLAUDE.md -- sections concernees

CLAUDE.md est charge a chaque session : il reste **sous 6 Ko** (verifier avec `wc -c CLAUDE.md`).
Quand un jalon est complete, dans le meme commit :

1. **Etat** (CLAUDE.md) : Dernier jalon, Jalon en cours, Prochaine session
2. **Historique** : ligne du jalon dans `Docs/Roadmap_Gameplay.md` (jamais de liste de jalons dans CLAUDE.md)
3. **Dettes** : `Docs/Dettes.md` -- supprimer les resolues, ajouter les nouvelles
4. **Gotchas** : `Docs/Architecture/Regles_BP.md` -- seulement une regle critique qui touche plusieurs systemes
5. **Carte** : `Docs/Architecture/Carte_Architecture.md` -- une ligne par systeme ; detail dans `Systemes_Reference.md`
6. **Ligne `Derniere mise a jour`** de CLAUDE.md : date du jour

---

## Blueprint Snapshot Layer -- PROTOCOLE PERMANENT (sorti de CLAUDE.md le 19/12/2026)

### Pourquoi
Le MCP UE5.9 ne donne acces aux graphes que quand l'editeur est ouvert, et une session sans editeur ne voit que les fiches.
Les fiches gardent ce que le graphe ne dit pas (role, dependances, intentions, gotchas, dettes) et un resume
des variables/fonctions, regenere depuis le graphe reel.

### Structure
Docs/Blueprints/[BP].md, Docs/DataTables/[DT].md, Docs/Structs/[S].md -- liste a jour dans Docs/Blueprints/INDEX.md

### Format d'un fichier snapshot (allege depuis 15/12/2026)
Chaque fichier `Docs/Blueprints/[BP].md` contient :
- Role, Path UE5
- Variables et fonctions : liste regeneree depuis le graphe (ListVariables / ListFunctions / DSL Read), sans detail nœud par nœud
- Intentions de conception et gotchas (ce que le graphe ne montre pas)
- Dependances : qui appelle ce BP, qui il appelle
- Dettes actives liees a ce BP
- Date et jalon du dernier snapshot

### Quand mettre a jour
- **Fin de chaque jalon** qui modifie un BP -> mettre a jour le fichier snapshot correspondant
- **Pas a chaque commit** -- granularite = jalon
- **Nouveau BP cree** -> creer son snapshot avant la fin de la session
- **INDEX.md** -> mis a jour en meme temps que chaque snapshot

### Qui fait quoi
- **Claude Code** : regenere les fiches depuis le graphe reel via MCP en fin de jalon et committe
- **Nico** : ne touche pas a ces fichiers manuellement

### Regle de lecture en debut de jalon
Avant de concevoir quoi que ce soit sur un BP, lire sa fiche dans `Docs/Blueprints/`.
Si l'editeur UE5.9 est ouvert, relire aussi le graphe reel (il fait foi) ; si fiche et graphe divergent, regenerer la fiche.

### Commit message pour les snapshots
```
doc: Blueprints/[BP].md - snapshot [NomJalon]
```

---

---

## Checklist de fin de session

Avant de clore une session productive, verifier mentalement :

- [ ] Journal mis a jour avec entree datee
- [ ] CLAUDE.md : section Etat a jour, taille < 6 Ko
- [ ] Dettes.md / Carte_Architecture.md / Regles_BP.md mis a jour si concernes
- [ ] Roadmap mise a jour si un jalon a change de statut
- [ ] Decisions.md mis a jour si une decision importante a ete prise ou un nouveau pattern etabli
- [ ] Fichier `Docs/Architecture/[Systeme].md` concerne mis a jour et coherent avec l'implementation
- [ ] `Project_Architecture_Index.md` reflète le bon statut du jalon complete
- [ ] Pas d'incoherence entre CLAUDE.md, Journal et fichiers d'archi (noms, statuts, dettes)
- [ ] `Derniere mise a jour` dans CLAUDE.md = date du jour
- [ ] Mode Claude Code : `git status` propre et a jour avec origin/main apres le push
- [ ] Confirmation explicite de Nico obtenue avant chaque commit
- [ ] Snapshots Blueprints mis a jour pour tout BP modifie dans le jalon
- [ ] INDEX.md mis a jour (date snapshot + statut)
---

## Erreurs frequentes a eviter

| Erreur | Consequence | Prevention |
|---|---|---|
| Remettre du detail dans CLAUDE.md | Tokens payes a chaque session | Detail dans Docs/, CLAUDE.md < 6 Ko |
| Committer sans confirmation | Perte de modifs locales de Nico | Attendre formulation explicite |
| Mettre a jour CLAUDE.md sans le Journal | Documentation incoherente | Checklist fin de session |
| Oublier Project_Architecture_Index | Statut jalon desynchronise | Checklist fin de session |
| Fichier d'archi pas mis a jour | Documentation diverge de l'implementation | Checklist fin de session |
| Incoherence CLAUDE.md / Decisions.md | Prochaine session part sur une base fausse | Comparer les sections concernees |
| Date incorrecte dans le journal | Historique faux | Utiliser la date reelle du jour |
| Entree de journal trop vague | Inutilisable en session future | Toujours noter cause + fix des bugs |