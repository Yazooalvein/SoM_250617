# Economie & Drops -- Shadow of Mana
# Spec design validee le 28/05/2026

---

## 1. Double monnaie

Deux ressources distinctes, deux usages distincts.

| Ressource | Gagnee via | Utilisee pour | Perdue a la mort |
|-----------|-----------|---------------|-----------------|
| **Essence de Mana** | Ennemis, quetes, exploration | Niveaux globaux, investissement deites, forge armes | Oui -- recuperable sur place (DS-like) |
| **Pieces d'Or (PO)** | Ennemis, coffres, quetes | Marchands (objets, armures, consommables) | Non |

L'Essence = progression long terme, ressource precieuse avec risque.
Les PO = economie du monde, filet de securite stable.

---

## 2. Drops ennemis

### Ce que droppent les ennemis

| Type de drop | Mechanique |
|-------------|-----------|
| Essence de Mana | Toujours -- quantite variable selon type ennemi |
| Pieces d'Or | Toujours -- quantite variable selon type ennemi |
| Objet consommable | Aleatoire -- % de chance selon type ennemi |
| Materiau de forge | Aleatoire -- % de chance selon type ennemi |
| Coffre | Aleatoire -- gimmick Seiken, % de chance selon type ennemi |

### Calibrage par type d'ennemi

| Type | Essence | PO | Drop objet | Drop materiau |
|------|---------|-----|-----------|---------------|
| Ennemi faible | 15-25 | 5-10 | 15% | 8% |
| Ennemi standard | 35-50 | 15-25 | 20% | 12% |
| Ennemi elite | 80-120 | 40-60 | 25% | 18% |
| Mini-boss (respawn) | 200-300 | 100-150 | 40% | 30% |
| Boss (no respawn) | 500-800 | 300-500 | Garanti x1 | Garanti x1 |

**Implementation C1 (ENEMY-Base, 15/12/2026)** : l'Essence droppee = colonne EssenceDrop de la table de progression de l'ennemi, donc elle monte avec son niveau (DT_Prog_EnemyBase : 15 / 20 / 27 aux niveaux 1 a 3). Calibrage niveau x type -> SESSION-Economie.

Valeurs a ajuster au playtest. Avec bonus Corruption x1.60, un joueur risque peut reduire le grind d'Essence d'environ 35%.

### Coffres droppes par ennemis

Gimmick Seiken : certains ennemis peuvent dropper un coffre a leur mort.
Contenu du coffre : objet consommable, materiau, ou PO en quantite elevee.
Le taux de drop coffre est inclus dans le % drop objet ci-dessus.

---

## 3. Coffres fixes

Coffres places dans le monde par l'equipe de design.
- **Coffres caches** : recompensent l'exploration, contenu superieur
- **Coffres standards** : jalonnent les zones, contenu moyen
- Coffres ouverts = sauvegardes, ne respawnent pas

---

## 4. Consommables

### Table des consommables (style Secret of Mana)

| Objet | Effet | Prix PO marchand |
|-------|-------|-----------------|
| Bonbon | Regen PV faible | 10 |
| Noix | Regen PV moyen | 25 |
| Miel | Regen PV fort | 50 |
| Plante | Regen Mana | 35 |
| Herbe | Purge effet de statut | 30 |
| Essence Purifiee | Reduit Corruption -15 | 80 |
| Fragment d'Essence | +Essence immediate (voir 10.4) | 50 (petit) |
| Repas (buff drop) | +% drop temporaire (duree X min) | 120 |

### Regles consommables

- Stock max porte : **5 unites par type** (19/12/2026, voir Items_Design.md) ; surplus au stockage de fontaine, refill auto
- Utilisation : via quickslot ou radial dedie objets (a ajouter -- C7-HUDPolish)
- Utilisables en combat avec animation courte interruptible
- Rechargement Fontaine de Fee : prend dans le stock mondial accumule (drops + achats)
  -- pas de recharge infinie, il faut farmer ou acheter
- Taux de drop augmente uniquement via Repas (buff temporaire) -- pas de stat permanente

---

## 5. Materiaux de forge

### Categories

| Tier | Nom placeholder | Sources | Usage |
|------|----------------|---------|-------|
| Commun | Graine de Mana | Drop ennemi commun ~8-12% | Upgrades de base armes/armures |
| Rare | Cristal de Mana | Drop ennemi rare ~3-5%, boss garanti | Upgrades avancees |
| Special | Essence Cristallisee | Exploration, recompenses quetes, boss | Upgrades ultimes |

### Forge narrative (style Secret of Mana)

- Les upgrades d'armes suivent une progression narrative : upgrade N+1 disponible SEULEMENT apres le jalon narratif associe
- Les materiaux empeche le rush immediat meme quand le jalon est atteint
- Materiaux NON lies aux elements -- ressources universelles pour toutes les armes
- Prerequis de niveau pour equiper : a definir en C5-Equipment

---

## 6. Equipement (slots hors armes)

3 slots : Casque, Armure, Accessoire.
Stats apportees : Defense + Resistance uniquement.
Achat chez marchands (PO) ou trouve en coffres/drops boss.

| Slot | Stats | Prix PO indicatif |
|------|-------|-------------------|
| Casque basique | +Defense, +Resistance | 150-300 |
| Armure basique | +Defense, +Resistance | 200-400 |
| Accessoire | +Defense, +Resistance | 200-350 |

Prerequis de niveau pour equiper : a definir en C5-Equipment.
Pas de gestion de poids.

---

## 7. Cout sorts en Mana

### Formule
```
Cout Mana = Base + (NiveauSort * Multiplicateur)
```

| Categorie | Base | Multiplicateur | Niv 1 | Niv 5 | Niv 8 |
|-----------|------|----------------|-------|-------|-------|
| Attaque | 5 | 2 | 7 | 15 | 21 |
| Debuff | 4 | 2 | 6 | 14 | 20 |
| Heal | 4 | 1.5 | 6 | 12 | 16 |
| Buff | 3 | 1 | 4 | 8 | 11 |

Ultimes : a definir quand disponibles.

### ManaMax

- Stat separee de Magie (Magie = puissance, ManaMax = taille jauge)
- Monte avec le niveau global (comme PV)
- Cles SetStatValue : "ManaMax" / "ManaCurrent"

| Niveau | ManaMax |
|--------|---------|
| 1 | 60 |
| 2 | 68 |
| 3 | 76 |
| 5 | 92 |
| 10 | 132 |

+8 par niveau. Pas de regen Mana auto -- restauration via Fontaine ou Plante consommable.

---

## 8. Sauvegarde & respawn Fontaine

### Ce qui est sauvegarde (jamais perdu)

- Niveau global + stats + points distribues
- Armes trouvees / equipement
- Sorts debloques + niveaux de sorts
- Niveaux de deites investis
- Jalons narratifs
- Coffres fixes ouverts
- PO accumulated
- Essence depensee

### Ce qui est perdu a la mort

- Essence non depensee -- recuperable sur le lieu de la mort (DS-like)
- Double mort avant recuperation = Essence definitivement perdue

### Respawn Fontaine

- Ennemis normaux : respawnent a chaque visite
- Boss : jamais respawn
- Ennemis uniques narratifs : jamais respawn
- Stock consommables : recharge depuis stock mondial accumule

---

## 9. Points encore ouverts

| Sujet | Lie a |
|-------|-------|
| Duree du buff Repas | C5-Equipment ou session Economie |
| Prerequis de niveau equipement | C5-Equipment |
| Noms definitifs consommables (lore Seiken) | Session Lore |
| Prix PO marchands calibres | Playtest acte 1 |
| Taux drops calibres | Playtest acte 1 |
| Radial dedie objets vs integration radial existant | C7-HUDPolish |
| Corruption Phase 1 plafond 50 : quand exactement debloquer Phase 2 ? | Session Lore Ombre |

---

## 10. Calibrage (SESSION-Economie, 19/12/2026) -- VALIDE Nico (sauf points marques)

Principe : cote evolution aussi, le jeu doit etre difficile (style Souls). L'Essence est toujours plus rare que ce qu'on veut en acheter : niveau, armes, deites et purge se disputent la meme ressource.

### 10.1 Courbe de niveau hero (remplace 100 x 1.5^(N-1) de Stats_Progression)
**Cout du niveau N -> N+1 = 50 x N^1.8** (arrondi).

| Niveau atteint | Essence cumulee | Cout du niveau suivant |
|---|---|---|
| 2 / 3 / 4 | 50 / 224 / 585 | 75 / 150 / ~600 |
| 8 | ~5 000 | ~1 900 |
| 10 | ~9 700 | ~3 100 |
| 20 | ~73 000 | ~11 000 |
| 40 | ~527 000 | ~38 000 |
| 55 / 60 | ~1.3 M / ~1.66 M | ~57 000 |

Niveaux vises : fin acte 1 = 9-10 (8 en sautant des mobs) ; acte 2 = 20 ; acte 3 = 40 ; fin de jeu sans grind = 55-60. **Fin de l'acte 1 = Eveil complet d'Ombre a l'ilot (C3)** ; Boss2 n'est qu'une etape (hero ~7-8).

**Revision 27/12/2026 (niveau max 25, Nico)** -- remplace la cible 9-10 et les chiffres du 10.3 : en tuant tout une fois sans forge, hero 20 devant l'Artificier et 22 apres ; un 2e passage de C4b paie la forge ou donne 24 ; 25 = farm. Essence des mobs et boss x1.7 a partir du niveau 9 (Outils/tables_mobs.py).

### 10.2 Drops
- Essence d'un mob = **Base(niveau) x multiplicateur de type** ; Base(niveau) = cout du niveau hero attendu dans la zone / 12 (un niveau = 10-15 kills standard). Faible x0.55, standard x1, elite x2.2. Table de reference niveau -> Essence : a creer avec les DT_Prog_* (valeurs C1 15/20/27 = POC, a remplacer).
- Boss = 1 a 2 niveaux hero : Boss1 ~600 (niveau 5), Boss2 ~1 900.
- PO : par type uniquement (table section 2), pas de scaling par niveau en C2.

### 10.3 Budget acte 1 (jusqu'a l'ilot)
- Depenses souhaitables : niveau 10 (~9 700) + forge 1->3 (~1 000) + montee Lumina/Luna (~500) = ~11 200. Talents de magie et deites : acte 2 (budget a definir en SESSION-LoreDeites).
- Gain en faisant tous les mobs : **~9 500** (Fragments inclus). Choix : niveau 10 sans arme montee, ou niveau 9 + forges. En sautant des mobs : ~4 800 = niveau 8.
- Le grind comble l'ecart mais reste risque (Essence perdue a la mort, respawn au repos, bonus Corruption x1.60).

### 10.4 Fragments d'Essence (nom provisoire) -- Essence contre or ou drop rare
- Consommable a usage immediat, valeur fixe d'Essence (comme l'ame de soldat de DS). Porte 5 par type + stockage fontaine ; **non perdu a la mort**.
- Drop : 2% mob standard, 8% elite, 30% mini-boss ; ~10% de l'Essence de l'acte.
- Acte 1 : petit = 100 (zones 1-2), moyen = 250 (zones 4-5).
- Marchand : petit = 50 PO (1 PO = 2 Essence, sous le ratio de farm ~2.5), **stock limite ~500 Essence par acte, sans reassort**. Les PO entrent ainsi en concurrence avec consommables et armures.
- Valeurs des actes suivants : a recaler avec le budget de chaque acte.

### 10.5 Forge (Essence)
Plafond de niveau d'arme : acte 1 = 3, acte 2 = 5, acte 3 = 6, acte final = 7-9 (sanctuaires de deites). Cout ~50% du cout du niveau hero attendu :

| Passage | 1->2 | 2->3 | 3->4 | 4->5 | 5->6 | 7+ |
|---|---|---|---|---|---|---|
| Essence | 150 | 800 | ~3 500 | ~6 000 | ~11 000 | ~28 000+ |

Lot de materiaux : **2 de chaque** (3 mobs du palier) en C2, 3 puis 4 ensuite. Drop du materiau propre a chaque mob : **20%** (~10 kills par type). Pas de PO a la forge.

### 10.6 Purge de Corruption (fontaine)
75-99% : 25% du cout du niveau hero actuel ; 100% : 100% de ce cout ; 0-74% gratuit. Essence insuffisante : le repos reste possible (soin, save, respawn) mais sans purge.

### 10.7 Niveaux d'ennemis (SYS-ZoneLevel)
Z1 : 1-2 ; Z2 : 2-3 ; Boss1 : **5** (aligne sur Boss1_Design) ; Z4 : 4-5 ; Z5 : 5-7 ; Boss2 : 8.

### 10.8 A valider au playtest
Taux de drop (Fragment 2/8/30%, materiaux 20%), prix PO, valeurs de fragments, coefficient 12 kills/niveau.

---

*Cree le 28/05/2026 -- session design Economie & Drops*
*Prochaine mise a jour prevue : C5-Equipment (forge, prerequis, calibrage)*
