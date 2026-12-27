# Continent sud -- plan des cartes de l'acte 1 (brouillon du 25/12/2026)

Statut : **PROPOSITION, a valider par Nico**. Schema : Continent_Sud_Plan.svg / .png. Lore : Lore_ShadowOfMana.md (Mapmonde), carte : Docs/Lore/Mappemonde_SoM.png.
Repere : depart du village du heros = (0, 0) ; nord = +X Unreal, ouest = -Y. Ordres de grandeur pour le greybox.

## Vue d'ensemble
| Carte | Nord / Ouest | Taille | Chemin principal | Niveaux | Fontaines | Etat |
|---|---|---|---|---|---|---|
| C2a Village du heros -> Mante | 0 | 200 x 250 m | existant | 1-6 | 1 + arene | fait |
| C2b Pied des monts | +0,3 km | 320 x 280 m | ~1 km | 6-10 | 2 | fait |
| C2c Interieur de la montagne | +0,7 km | 270 x 330 m | ~600 m | 10-14 | village, mines | greybox a reprendre |
| C3 Flanc ouest du volcan | +0,9 km, ouest 0,4 | 600 x 550 m | ~900 m | 12-14 | 1 | a faire |
| C4a Canyon des sables | +1,4 km, ouest 0,5 | 500 x 450 m | ~700 m | 17 (Fauve) | 1 | a faire |
| C4b Desert | +1,9 km, ouest 0,9 | 550 x 400 m | ~700 m | 17-20 | 1 | a faire |
| C5 Village du sable et port | +2,3 km, ouest 1,3 | 500 x 350 m | ~400 m | a recaler (temple) | 1 | a faire |

Une carte Unreal par region (C2 = region actuelle, C3, C4, C5) ; le voyage entre fontaines reste limite a la region.

## Paysage commun (a poser des le greybox)
- **Volcan** : repere du continent, sommet a ~1,4 km au nord et 250 m a l'est, ~400 m de haut. Visible des C2b (depuis la grotte), a droite pendant tout C3, derriere en C4.
- **Mer** : toujours a gauche (ouest) a partir de C3 ; c'est elle qui ferme les cartes (falaises puis plages).
- **Monts de Gnome** : enneiges, derriere le joueur depuis C3 et au fond depuis le desert.
- **Empire** : silhouette de forteresse au nord-est, visible depuis C4b ; jamais traverse en acte 1.
- **Arbre Mana** : en piteux etat, au nord, domine toute la carte du jeu (tous les continents) ; revele au belvedere de C4a (25/12).
- **Air legerement epais** sur C3 et C4a : la vue lointaine est cachee jusqu'au belvedere.
- **Une seule fontaine par carte** en acte 1 pour les cartes a venir ; forge du garcon loup a la fontaine. Detail : Acte1_Sortie_Plan.md.
- Chaque carte utilise ces quatre silhouettes comme maillages d'horizon : le joueur voit d'ou il vient et ou il va.

## C2c -- Interieur de la montagne (a reprendre)
- **Tout en souterrain** : village troglodyte des nains dans une grande caverne (voute 25-30 m, puits de lumiere, ponts, maisons creusees), Mines plus basses et plus etroites.
- **Gardien (Boss2)** a l'entree du village / des Mines (arene deja greyboxee) : le heros s'y eveille a la Corruption (Eveil d'Ombre etape 1). La Pretresse et la Suivante sont bloquees par une chute de pierres.
- Parcours : Gardien -> village (F, forge, arc) -> Mines en 3 etages (-12 / -24 / -36 m), ~400 m -> ascenseur qui **descend** -> salle du **Jewel** (-58 m) -> Colosse (PNJ) et Gnome (deite) liberes -> retour au village.
- **Raccourcis, tous internes aux Mines** (salle d'entree = descente + porte + grand monte-charge) : R1 porte depuis l'etage B ; R2 monte-charge du fond (24 m) qui evite les etages A, B, C avant le Jewel.
- Fontaines : village, puis salle du **Jewel** (corrompue jusqu'a sa mort ; zone reutilisee bien plus tard). Aucune dans les Mines.
- **Sortie ouest du village**, verrouillee tant que le Jewel est vivant (`RequiredBossID` de BP_Shortcut_Door existe deja) -> C3.

## C3 -- Flanc ouest du volcan ("terres de cendre")
- Paysage : sortie de tunnel en balcon sur la mer (lointain noye de cendres), puis roche noire, cendre, arbres calcines, fumerolles, coulees de lave figee puis vive. Ciel orange charge, cendres qui tombent.
- Parcours : sortie (F) -> pente de cendre -> foret brulee -> **coulee a contourner par le littoral** (boucle + raccourci) -> porte du domaine du volcan, fermee (on voit l'interieur, acte 2) -> corniche nord -> C4a.
- La lave est le mur de droite, la falaise maritime le mur de gauche.
- Ennemis : blobs de lave (variante), chauves-souris (art deja importe), un lezard de braise (nouveau). Facultatif : grotte de materiaux.

## C4a -- Canyon des sables (transition)
- Paysage : la roche noire devient ocre ; gorges etroites, arches naturelles, oasis seche, ossements. Lumiere dure.
- Parcours : descente dans le canyon -> fontaine dans un abri -> boucle haute / basse -> debouche sur les dunes (vue sur tout le desert).
- Ennemis : loups maigres (variante), scorpion (nouveau). Boss facultatif possible.

## C4b -- Desert
- Paysage : dunes, ruines a demi ensevelies, caravane abandonnee. **La capitale imperiale, a l'est du continent, se voit au loin** (horizon seulement, pas traversee).
- Parcours : dunes avec reperes (mats, ruines hautes) pour ne pas se perdre -> oasis (F) -> route de la cote.
- A trancher : garde-t-on un poste avance de l'Empire et son capitaine (premier boss humain) ?

## C5 -- Village du sable et port
- Paysage : maisons en adobe, toiles, palmiers, quais en bois, bateaux ; mer turquoise. Coucher de soleil pour la fin d'acte.
- Contenu : fontaine, marchand, repos, habitants sous l'occupation, embarquement.
- Depart en bateau -> naufrage sur l'ilot -> **temple d'Ombre (Eveil etape 2)** -> port de la Lune : fin de l'acte 1.

## Decisions de Nico (25/12/2026)
- Gardien = Boss2 a l'entree du village des nains ; boss de fin des Mines = Jewel (libere Colosse et Gnome).
- La Suivante accompagne le groupe des le debut ; elle ne tombe pas avec eux au Boss1 ; au Boss2 elle est bloquee avec la Pretresse par une chute de pierres.
- Le heros ne peut utiliser les magies qu'apres la fin de l'acte 1 (eveil total).
- Niveau maximum de l'acte 1 : 25.

## Reponses de Nico (25/12/2026, 2e serie)
- Essence : formule inchangee jusqu'a 10, hausse douce ensuite (~54 000 au total jusqu'a 25) ; la forge, ouverte des la montagne, consomme aussi de l'Essence.
- Magie pendant l'acte 1 : **seule la Pretresse** lance des sorts. Le heros a partir de l'acte 2 ; la Suivante s'eveille a Luna a l'acte 2.
- C4b : petit poste avance imperial + capitaine (introduction de l'Empire).
- Jewel = Jewel Eater (taille et comportement revus avec les mobs des Mines).
- Apres le Gardien : semi-eveil, le passage s'ouvre, le heros s'evanouit et se reveille au village, entoure de la Pretresse, la Suivante et le garcon loup.
- Apres le Jewel : le garcon loup suit le groupe et sert de forgeron de fortune ; pas le Forgeron. Retour au forgeron nain a l'acte 2 pour un sujet precis.
- **PNJ accompagnateurs : mis de cote** (pas encore developpes).

## Production proposee
1. Reprendre C2c en souterrain + salle du Boss + sortie ouest.
2. Maillage du continent (relief, mer, volcan) a basse resolution : sert d'horizon a toutes les cartes.
3. Greybox C3, puis C4a, C4b, C5 ; playtest entre chaque.
4. Ennemis nouveaux et boss apres que tous les parcours sont valides.
