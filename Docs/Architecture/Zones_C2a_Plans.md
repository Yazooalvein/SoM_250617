# Plans de boucle -- zones 1 a 3 (SESSION-ZonesA2, proposition du 20/12/2026)

> **20/12/2026 : le schema de Nico (une map, 2 fontaines, boucle + porte + echelle, mini-boss facultatif, sortie vers la zone Mantis) REMPLACE ce plan pour la region C2a ; voir Journal_Modifications.md (MAP-VillageExit). Ce fichier reste comme archive d'idees (niche cachee, squelette, ravin-repere).**

Statut : **PROPOSITION de Claude, redigee en l'absence de Nico, a valider/corriger.** Aucune decision n'est actee. Cadre : Level_Design_DS.md (grammaire, mesures) et Zones_C2.md (contenu). Distances calees sur course 550 cm/s, sprint 700 cm/s, roulade ~330 cm. Les chiffres sont des ordres de grandeur pour le greybox, a regler au playtest.

## 0. Region C2a en une phrase
Le heros quitte le village par un chemin qui descend vers une fosse ; il remonte un couloir ; au bout, l'arene de la Mante. Trois aires, deux fontaines de zone (F1, F2), une fontaine d'arene (F3, apres la victoire). Un raccourci par zone ramene a la fontaine precedente.

## 1. Graphe des aires

```
 [Village]
     |
   [F1 Depart] --(Z1 boucle)--> [Z1-C Clairiere haute] --raccourci A (barre)--> retour F1
     |
   [Z1-B Sentier a Lapyn x3-4]
     |
   [Z1-D Rampe vers la fosse]  <== vue sur la tour/repere de F2 (coupee par un ravin)
     |
   [Z2-A Fosse]  (Sporgnon x2, Dardelle x1)
     |       \
     |     [Z2-E Niche de coffre] (objet cache)
   [Z2-B Remontee, couloir]  (Sporgnon + Dardelle)
     |
   [Z2-C Squelette + hache 1H] (tuto radial)
     |
   [F2] --raccourci B (echelle / grille)--> vers Z2-A (boucle courte) 
     |
   [Z3 Arene de la Mante] (brume a l'entree)  ... F3 apparait apres Boss1
```

## 2. Zone 1 -- Sortie du village (Lapyn, niveaux 1-2)

**Role :** apprendre deplacement, lock-on, combo, roulade. Pas de danger mortel.
**Fontaine F1** a l'entree (depart de la partie, activation = save).

| Aire | Contenu | Mesures proposees |
|---|---|---|
| Z1-A F1 | Fontaine, vue degagee vers une tour/arbre-repere en contrebas (repere de F2) | place ~12 x 12 m |
| Z1-B Sentier | 2 Lapyn isoles puis un groupe de 2 ; un tutoriel texte de lock-on | sentier 4-5 m de large, 40-50 m |
| Z1-C Clairiere haute | 1 Lapyn + un coffre/objet hors chemin (Bonbon) ; mene a une barre | place ~20 x 20 m, denivele ~3 m (rampe 25-30 deg) |
| Z1-D Rampe | descente vers la fosse, la tour-repere est visible mais separee par un ravin | rampe 6 m de large |

**Raccourci A (porte a barre)** : depuis Z1-C, une grille ne s'ouvre que depuis le cote clairiere ; elle ramene directement a F1 (apres ~25 m). Premiere boucle du jeu : on revient a F1 sans repasser par le sentier.
**Reveal-puis-detour :** F1 voit la tour de F2 ; le chemin direct est coupe par un ravin ; le vrai chemin est le sentier -> rampe.
**Objet cache :** un Bonbon/Noix sur une corniche accessible depuis Z1-C par un petit saut (25 cm : seulement une marche haute, pas un saut de plateforme).
**Duree cible (ordre de grandeur) :** F1 -> F2 en 4-6 min a la premiere traversee, 1.5 min avec le raccourci.

## 3. Zone 2 -- Fosse et couloir (Sporgnon + Dardelle, niveaux 2-3)

**Role :** gerer des mobs a distance (Dardelle) et a effet (Sporgnon : spores, imparable), preparer le heros a la garde, au lock-on et au radial.
**Fontaine F2** juste avant l'arene (apres le squelette, pas apres le boss).

| Aire | Contenu | Mesures proposees |
|---|---|---|
| Z2-A Fosse | Cuvette 25 x 25 m ; 2 Sporgnon + 1 Dardelle ; du couvert (piliers, rochers) | fond a -4 m par rapport au bord, rampes de 35 deg |
| Z2-E Niche | Coffre (consommable, ex. Herbe ; teste la purge apres SYS-StatusEffects) ; entree cachee derriere un pilier | 5 x 5 m |
| Z2-B Remontee | Couloir qui monte ; 1 Sporgnon dans l'axe, 1 Dardelle en hauteur ; la tour-repere est de plus en plus proche | couloir 4-5 m x 40 m, pente 20 deg |
| Z2-C Squelette | Squelette d'aventurier + **hache 1H** (BP_WeaponPickup + UI_TutorialMessage radial) ; aire calme sans mob | 10 x 10 m |
| F2 | Fontaine + vue sur la porte de brume de l'arene | -- |

**Raccourci B (echelle ou ascenseur de corde)** : depuis F2, une echelle descend vers le fond de Z2-A (aller-retour F2 <-> fosse en 15 s), utile apres une mort. S'ouvre depuis le haut (F2).
**Enchainement :** le heros ne revient pas a F1 apres une mort : il revient a la derniere fontaine ; si F2 est activee, la remontee Z2-B n'est plus necessaire (raccourci B + F2).
**Regle :** aucun mob ne bloque le raccourci avant son ouverture ; aucune fontaine entre F2 et le boss.

## 4. Zone 3 -- Arene de la Mante (Boss1, niveau 5)

**Role :** premier boss, Pretresse (soin a 10 % PV), pas de mort possible la premiere fois (Boss1_Design.md).

| Aire | Contenu | Mesures proposees |
|---|---|---|
| Z3-A Antichambre | Porte de brume, 8 m avant l'arene ; texte du boss | 8 x 10 m |
| Z3-B Arene | Disque ~32 m de diametre ; BP_BossArenaTrigger ; Pretresse au bord, non ciblable ; 2 a 3 piliers de quartz pour couvert | >= 30 m (DS), hauteur libre >= 6 m |
| Z3-C Fontaine d'arene (F3) | **Apparait apres la victoire** (BP_Fountain_Actor.RequiredBossID) ; sortie vers C2b | pres de la sortie |

## 5. Checklist (Level_Design_DS.md section 5) appliquee

- [x] Prochaine fontaine visible depuis F1 (tour) -- chemin coupe par un ravin
- [x] Chaque raccourci revient a une fontaine activee (A -> F1, B -> fosse via F2)
- [x] Pas de fontaine avant un boss ; F3 absente avant la victoire
- [x] Au moins un objet cache par zone (corniche Z1, niche Z2)
- [ ] A verifier au greybox : camera dans le couloir Z2-B ; lisibilite du ravin ; hauteur du pilier de la niche

## 6. IDs proposes (pour SYS-Shortcuts / fontaines)

| Objet | ID |
|---|---|
| Fontaines | F1 = `Fountain_C2a_Depart` ; F2 = `Fountain_C2a_Fosse` ; F3 = `Fountain_C2a_Boss1` (reprend l'existante `Fountain_C1_Boss1` ?) |
| Raccourcis | `Shortcut_C2a_Z1_Barre` ; `Shortcut_C2a_Z2_Echelle` |
| RegionID | `C2a_VillageExit` |

## 7. Questions ouvertes (A VALIDER)

1. Les IDs de fontaines C1 existants (`Fountain_C1_Depart`, `Fountain_C1_Boss1`) : les garder pour ne pas casser les saves, ou renommer ?
2. Y a-t-il un "village" jouable a l'entree de F1 (avec PNJ), ou seulement le depart ?
3. Le heros arrive-t-il avec 2 Bonbons + 1 Herbe (kit actuel) : l'Herbe est inutile avant les effets de statut ; la premiere vraie utilite = Sporgnon (poison).
4. Le raccourci B est-il une echelle (v1) ou un ascenseur ? Je propose l'echelle (plus simple).
5. Le squelette est a modeliser (art) ; en greybox, un placeholder.
