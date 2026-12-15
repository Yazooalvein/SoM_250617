---
name: som-commit-protocol
description: "Protocole obligatoire pour toute ecriture, mise a jour ou commit sur le repo GitHub du projet Shadow of Mana (SoM). Declencher des que Nico dit 'mets a jour la doc', 'committe', 'note ca dans le journal', 'mets a jour CLAUDE.md', ou demande toute modification d'un fichier du repo SoM_250617. Ce skill definit l'ordre exact des operations, le format des entrees de journal, et les verifications a faire avant chaque ecriture. Ne jamais ecrire sur le repo sans avoir suivi ce protocole."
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

## Mode Claude Code (repo local) -- mode par defaut depuis le 14/12/2026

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

## Mode chat claude.ai (MCP GitHub) -- protocole avant tout `create_or_update_file`

A utiliser seulement quand l'ecriture se fait depuis le chat claude.ai, sans acces au repo local.

### 1. Donner les commandes pour le push cote dev

Avant toute chose, il faut que Nico puisse faire son push :
```
git add .
git commit -m "[resume light des modifications/jalons atteints depuis le precedent commit]"
git push
```

### 2. Recuperer le SHA courant
Toujours faire un `github:get_file_contents` du fichier cible **juste avant** d'ecrire.
Ne jamais reutiliser un SHA d'une lecture anterieure dans la conversation -- il peut etre perime.

```
owner: Yazooalvein
repo: SoM_250617
branch: main
path: [chemin du fichier cible]
```

Extraire le champ `sha` de la reponse et l'utiliser dans le parametre `sha` de `create_or_update_file`.

### 3. Verifier les modifs locales

Demander a Nico : **"Est-ce que tu as des modifications locales non pushees ?"**

- Si oui -> Nico pushe d'abord, puis Claude ecrit ensuite
- Si non -> proceder

### 4. Effectuer l'ecriture

Utiliser `github:create_or_update_file` ou `github:push_files` (multi-fichiers) avec :
- `sha` : recupere a l'etape 2
- `message` : format conventionnel (voir ci-dessous)
- `branch` : main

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
| `CLAUDE.md` | Jalons changent de statut, nouvelle dette, changement archi, note technique importante |
| `Docs/Journal_Modifications.md` | A chaque session productive |
| `Docs/Roadmap_Gameplay.md` | Un jalon change de statut ou un nouveau jalon est cree |
| `Docs/Architecture/Decisions.md` | Une decision importante est prise (abandon, choix archi, gotcha, nouveau pattern) |
| `Docs/Architecture/[Systeme].md` | L'architecture d'un systeme change ou est implementee |
| `Docs/Architecture/Systemes_Reference.md` | Un systeme est valide ou un gotcha Blueprint est decouvert |
| `Docs/Project_Architecture_Index.md` | Un jalon change de statut ou un nouveau fichier doc est cree |
| `Docs/Architecture/ART_Pipeline_Session.md` | Un test du pipeline art passe ou echoue, une decision ou une question du pipeline evolue |
| `Docs/Architecture/ART_Pipeline.md` | Une convention d'export, une regle de routage ou un outil du pipeline change |
| `Docs/Blueprints/INDEX.md`       | Quand un snapshot BP est cree ou mis a jour |
| `Docs/Blueprints/[BP].md`        | Apres chaque jalon modifiant ce Blueprint   |

**Regle de coherence** : si un jalon est marque complet dans `CLAUDE.md`, il doit aussi
apparaitre dans `Journal_Modifications.md`, `Roadmap_Gameplay.md` et `Project_Architecture_Index.md`.
Les quatre fichiers se mettent a jour dans la meme session.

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
- Garder ~5 entrees dans le journal ; deplacer les plus anciennes dans `Docs/Archives/Journal_Modifications_2025-2026.md`

---

## Mise a jour de CLAUDE.md -- sections concernees

Quand un jalon est complete, mettre a jour **toutes** ces sections dans le meme commit :

1. **Jalons completes** : ajouter `- [x] [Jalon] VALIDE PIE (JJ/MM/AAAA)`
2. **Dettes techniques** : supprimer les dettes resolues, ajouter les nouvelles
3. **Prochains jalons** : reordonner si necessaire, supprimer le jalon termine
4. **Regles transverses** : ajouter seulement une regle critique qui touche plusieurs systemes
5. **Architecture cle -- carte** : une ligne par systeme ; le detail et les gotchas vont dans `Docs/Architecture/Systemes_Reference.md`
6. **Ligne `Derniere mise a jour`** : toujours mettre la date du jour en bas du fichier

---

## Checklist de fin de session

Avant de clore une session productive, verifier mentalement :

- [ ] Journal mis a jour avec entree datee
- [ ] CLAUDE.md mis a jour (jalons, dettes, notes techniques)
- [ ] Roadmap mise a jour si un jalon a change de statut
- [ ] Decisions.md mis a jour si une decision importante a ete prise ou un nouveau pattern etabli
- [ ] Fichier `Docs/Architecture/[Systeme].md` concerne mis a jour et coherent avec l'implementation
- [ ] `Project_Architecture_Index.md` reflète le bon statut du jalon complete
- [ ] Pas d'incoherence entre CLAUDE.md, Journal et fichiers d'archi (noms, statuts, dettes)
- [ ] `Derniere mise a jour` dans CLAUDE.md = date du jour
- [ ] Mode Claude Code : `git status` propre et a jour avec origin/main apres le push
- [ ] Mode chat claude.ai : tous les SHA recuperes frais avant chaque ecriture
- [ ] Confirmation explicite de Nico obtenue avant chaque commit
- [ ] Snapshots Blueprints mis a jour pour tout BP modifie dans le jalon
- [ ] INDEX.md mis a jour (date snapshot + statut)
---

## Erreurs frequentes a eviter

| Erreur | Consequence | Prevention |
|---|---|---|
| Reutiliser un SHA ancien | Conflit / echec silencieux | Toujours `get_file_contents` juste avant d'ecrire |
| Committer sans confirmation | Perte de modifs locales de Nico | Attendre formulation explicite |
| Mettre a jour CLAUDE.md sans le Journal | Documentation incoherente | Checklist fin de session |
| Oublier Project_Architecture_Index | Statut jalon desynchronise | Checklist fin de session |
| Fichier d'archi pas mis a jour | Documentation diverge de l'implementation | Checklist fin de session |
| Incoherence CLAUDE.md / Decisions.md | Prochaine session part sur une base fausse | Comparer les sections concernees |
| Date incorrecte dans le journal | Historique faux | Utiliser la date reelle du jour |
| Entree de journal trop vague | Inutilisable en session future | Toujours noter cause + fix des bugs |