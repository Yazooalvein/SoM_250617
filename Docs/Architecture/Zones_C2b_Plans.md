# Plan C2b -- Pied des monts (draft du 24/12/2026)

Statut : **DESIGN valide par Nico (24/12/2026)**, grotte a decider. Schema : Zones_C2b_Plan.svg. Cadre : Level_Design_DS.md, Zones_C2.md. Distances et hauteurs = ordres de grandeur pour le greybox.

## Gabarit
- Emprise ~260 x 220 m, denivele +60 m, ~600 m de chemin principal (nettement plus grand que C2a)
- Couloirs de combat >= 4 m ; etranglements de 2 m seulement sans combat (camera)
- F1 = fontaine a l'arrivee (nouvelle region, le voyage entre fontaines est limite a la region) . **Une seule fontaine** (decision Nico 24/12 : F2 supprimee), la carte se joue sur les raccourcis
- Vue depuis F1 : le pont releve au-dessus du ravin et, tout en haut, la lueur de la grotte

## Parcours
| # | Aire | Hauteur | Contenu | Niveau |
|---|---|---|---|---|
| 1 | Derniers pres | 0 a +8 | Transition village -> montagne : herbe puis roche ; Lapyn puis un loup seul | 4 |
| 2 | Gorge sinueuse | +8 a +22 | Serree, virages sans visibilite ; blobs, meute en embuscade ; niche avec coffre Fouet | 4-5 |
| -- | Pont releve | +22 | Visible, infranchissable : levier de l'autre cote | -- |
| 3 | Fond du ravin | +10 | Detour : descente, torrent, cascade (objet derriere), echelle de 2 x 6 m | 4-5 |
| 4 | Corniches | +22 a +40 | Passages en hauteur, loups qui sautent d'en surplomb, chute volontaire vers une niche (coffre d'equipement, jalon SYS-Equipment a creer) | 5 |
| 5 | Carriere haute | +40 a +60 | Paliers, echafaudages gnomes, premieres taupes ; arene laterale du Loup alpha (facultatif, mort definitive ; lache la **manivelle** de R3 et un **croc** de craft pour la Hache) | 5-6 |
| 6 | Parvis de la grotte | +60 | Porte gnome, vue en arriere sur les plaines et le village | -- |

## Raccourcis
| ID | Liaison | Ouvert depuis | Effet |
|---|---|---|---|
| `Shortcut_C2b_Pont` (R1) | pont-levis sur le ravin | rive haute | evite le fond du ravin |
| `Shortcut_C2b_Monte` (R2) | monte-charge : tete du pont <-> debut de la carriere | carriere | evite les corniches ; retour rapide vers Alpha apres une defaite |
| `Shortcut_C2b_Nacelle` (R3) | nacelle de mine : gorge <-> fin de la carriere, par-dessus le ravin | carriere, **avec la manivelle d'Alpha** | gorge -> grotte direct ; visible a l'aller |

## Boucle
F1 -> pres -> gorge -> (pont coupe) -> ravin -> levier R1 -> corniches -> carriere -> monte-charge R2 -> Alpha -> nacelle R3 -> grotte.

## Questions ouvertes
1. Zones_C2.md place les **Mines** (zone 5 : taupes, F4, coffre Javelot) entre le pied des monts et le village. La grotte de fin = entree des Mines (carte suivante, proposition) ou tunnel direct vers le village ?
2. Pont-levis, monte-charge, nacelle : a creer (enfants de BP_Shortcut_Base).

## Mise a jour 25/12/2026 -- greybox v1 (fait foi sur le tableau ci-dessus ; le SVG montre l'ancien trace)
Carte : /Game/Maps/Test/L_C2b_Greybox (Outils/greybox_c2b.py).
- Approche a plat allongee en prairie (~290 m) avant l'ascension ; F1 a son debut ; ~1030 m au total (longueur validee)
- Ascension a flanc de falaise : paroi cote montagne, a-pic cote vide
- R2 = monte-charge vertical rive haute <-> balcon de la carriere
- R3 = nacelle **parvis <-> clairiere de la prairie** (remplace gorge <-> fin de carriere)
- **Boss a l'entree de la grotte** (arene de 36 m), d'ou l'interet de R3 ; la Pretresse ne doit pas pouvoir sauver le heros cette fois (raison a trouver)
- Mobs : Lapyn / Dardelle au depart seulement, ensuite loups, blobs, taupes
