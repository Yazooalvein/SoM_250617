# Weapons_Progression.md - Design Progression des Armes

## Objectif

Définir la boucle de progression des armes : montée en niveau par usage,
forge comme condition de déblocage de palier, et arbre de choix par arme.

Créé le : 30/05/2026

---

## 1. Progression par usage

### Principe
Chaque arme monte en niveau via l'usage en combat (nombre d'attaques portées).
Inspiration Secret of Mana : formule `9 - niveau actuel %` par usage (courbe décroissante),
identique au système magie.

### Structure de progression
- Niveau 1 → 2 : accessible dès le début, progression par usage
- Niveau 2 → 3+ : nécessite d'avoir forgé la version suivante de l'arme avant
  que l'XP commence à s'accumuler

### Parallèle avec la magie
| | Magie | Armes |
|---|---|---|
| Progression | Usage (par rôle) | Usage (par arme) |
| Cap de palier | Narratif (quête déité) | Forge (matériaux) |
| Récompense niveau | Sorts / paliers arbre | Choix dans arbre (stats/combos) |
| Rattrapage | Objet dédié (à définir) | Aucun |

---

## 2. Forge — Condition de déblocage

### Matériaux requis par forge
- **Drop commun x N** (mobs) : Minerai, Bois, etc. — type selon l'arme
- **Drop rare x 1** (Boss ou Récompense Narrative) : Essence de Mana, Graine de Mana, Esprit Mana, etc.

### Règle
Sans avoir forgé la version suivante, l'XP vers le niveau supérieur ne s'accumule pas.
La forge déverrouille l'accès au palier — la progression par usage fait le reste.

---

## 3. Arbre de progression par arme

### Structure
- Tous les X niveaux (à calibrer au playtest) : choix entre deux branches
- **Branche Combo** : nouveau step de combo, finisher, variante d'attaque
- **Branche Stat** : bonus de stat (dégâts, vitesse d'attaque, portée, etc.)
- D'autres types de choix possibles selon l'arme — à définir au cas par cas

### Philosophie
La dichotomie combo/stat crée une tension de gameplay naturelle :
- Joueur efficacité → stats
- Joueur exploration → combos et découvertes

Le contenu exact de chaque arbre est défini par arme dans un jalon dédié.

---

## 4. Accessibilité et end-game

### Principe
- ~50% des armes peuvent atteindre le niveau max naturellement via le jeu normal
- Les autres nécessitent des **quêtes annexes haut level**

### Quêtes annexes haut level
- Récompense : matériaux rares manquants (pas la forge complète directement)
- Le joueur garde le choix de quelle arme maxer avec les matériaux obtenus
- Crée une boucle end-game pour les completionnistes sans bloquer la progression principale

---

## 5. Decisions SESSION-ArmesMana (19/12/2026)

> **23/12/2026** : la regle "niveaux pairs = choix d'une passive" est remplacee par des points de talent (1 par niveau forge) et un arbre : niveau 2 Enchainement +1 ; niveau 3 Attaque +5, Vitesse +5 %.

### Armes
- Total prevu : 7 a 10 armes (liste complete = session dediee ulterieure).
- **C2 (5 armes, pour developper les specificites)** : epee 1M, hache 1M, arc, fouet, javelot.
- Emplacements C2 : epee = depart ; hache = zone 2 ; arc = pose a cote de la forge (test) ; fouet = coffre zone 4 ; javelot = coffre zone 5.

### Niveaux
- **9 niveaux par arme** (a la Secret of Mana). Debut au niveau 1.
- Gain a chaque niveau : augmentation de caracteristiques.
- Niveaux pairs (2, 4, 6, 8) : **choix d'une passive parmi 2 ou 3** (carac ou enchainement de combo). Niveau 3 = carac seule.
- La forge ne monte que de **niveau + 1** a la fois, si les prerequis sont remplis (narration + composants).
- **Plafond C2 : niveau 3** (un niveau par boss : Boss1 debloque 1->2, Boss2 debloque 2->3). La forge est au hub des Gnomes, avant l'arene Boss2 : le joueur y revient apres la victoire.

### XP d'arme (meme formule que la magie)

> **23/12/2026 (Nico)** : la formule (9 - niveau) % ci-dessous est ABANDONNEE pour les armes (~13 touches = moins de 4 mobs, trop rapide). On garde DT_WeaponXP : 0,48 % par touche au niveau 1 (~190 touches), a ajuster au playtest.
> Forge 1 -> 2 implementee (POC) : barre pleine + Boss1 + 150 Essence + materiaux (DT_ForgeRecipes).
- Gain par attaque portee = (9 - niveau) % de la barre du niveau courant.
- Coups pour remplir : N1->2 ~13 ; 2->3 ~15 ; 3->4 ~17 ; 5->6 25 ; 8->9 100.
- Multiplicateur de cout par arme, 1 par defaut, a regler au playtest.
- Le frein reel est la forge (materiaux + boss), pas l'XP.

### Materiaux de forge
- Lot commun par palier, **identique pour toutes les armes** ; differences possibles aux derniers paliers (a voir plus tard).
- Jusqu'au niveau 6 : materiaux rares **droppes par les mobs**. Le boss ne donne que le droit de forger le niveau suivant.
- Niveaux 7 a 8 (SESSION-LoreDeites 19/12/2026) : **toutes les armes peuvent monter niveau 8** ; composants difficiles a trouver (drops rares, recompenses de quetes complexes, drops de boss de donjon / contenu haut niveau, sanctuaires...). Pas de limite de quantite par arme.
- Niveau 9 = **transformation en Arme Mana** : composants **en nombre limite** et lies au lore (non definis) ; toutes les armes ne pourront donc pas l'atteindre. Debloque a l'acte final seulement.
- C2 : 1->2 = drops des zones 1-2 (Lapyn, Sporgnon, Dardelle) + Boss1 vaincu ; 2->3 = drops des zones 4-5 (loups, taupes, blobs) + Boss2 vaincu. Noms et quantites : SESSION-Economie.
- Croc venimeux (Grand Lapyn, 24/12/2026) : destine a l'epee niveau 5 (acte 2), garde en stock d'ici la.

### Passives niveau 2 (brouillon, a affiner au jalon de chaque arme)
| Arme | Choix |
|---|---|
| Epee 1M | Finisher en moulinet (enchainement) / Vitesse d'attaque + |
| Hache 1M | Coup lourd charge (enchainement) / Degats + / Brise-garde |
| Arc | Tir charge perforant / Cadence + |
| Fouet | Allonge + / Enchainement a distance / Agrippage |
| Javelot | Lancer / Perforation |

> **26/12/2026 (Nico)** : remplace le deblocage "Boss1 puis Boss2" ci-dessus -- voir Forge_Acte1_Proposition.md (Gardien, Jewel, Fauve, Artificier ; niveau 3 max en acte 1).

## 6. Points ouverts

| Sujet | Statut | Jalon cible |
|---|---|---|
| Valeur X | Resolu : niveaux pairs | - |
| Matériaux spécifiques par arme | Ouvert | Session Forge/Économie |
| Contenu exact de chaque arbre par arme | Brouillon niveau 2 (C2) ; reste ouvert | Jalon dédié par arme |
| Liste complete des 7-10 armes | Ouvert | Session dediee |
| Noms/quantites des materiaux | Ouvert | SESSION-Economie |
| Nombre de niveaux max par arme | Resolu : 9 (3 en C2) ; niveau 9 = Arme Mana, composants limites lies au lore | Lore |
| Composants niveaux 7-9 (sources, noms, quantites) | Ouvert, lie au lore | Sessions lore / actes 3-4 |
| Formule XP exacte (calibration) | Ouvert | C1-MagicUnlockSystem (mutualisé) |

---

## Références
- `Docs/Architecture/Magic_Progression.md` : système parallèle magie
- `Docs/Architecture/Weapons_System_Architecture.md` : architecture technique armes
- `Docs/Architecture/Decisions.md` : décisions d'architecture
