# C2b "organique" -- preparation (25/12/2026)

Statut : **genere (26/12)**, a valider en jeu : `/Game/Maps/Test/L_C2b_Organique_v2` (Outils/organique_c2b.py).
Ecarts avec la preparation : positions et trace conserves (zones elargies, pas de raccourcissement) ; aucun coffre
n'existe dans la carte actuelle (fouet, equipement) ; la navigation des ennemis est desormais continue du bas au haut
de la montagne (coupee sur le greybox).

## Choix de Nico (25/12)
- Trace : memes etapes et raccourcis, couloirs transformes en zones de combat, trajet un peu plus court.
- Roche : un melange de terrasses, de corniches vertigineuses et de gorges.
- Vides : bords bloques (barrieres invisibles) ; seules les chutes voulues restent.
- Sensation : voir ou l'on va (sommet et grotte visibles de loin, lieux du bas reconnaissables d'en haut).

## Traitement par etape (plan : Zones_C2b_Plan.svg, traces : Outils/greybox_c2b.py)
| Etape | Hauteur | Forme | Combat | Conserve |
|---|---|---|---|---|
| Prairie et derniers pres | 0 a +8 m | pres ouverts, premiers rochers ; montagne et grotte en vue | large, Lapyn puis premier loup | niche de la prairie |
| Gorge | +8 a +22 m | **gorge** encaissee a trois elargissements irreguliers | blobs, embuscade de loups | niche, coffre du fouet |
| Ravin (descente et fond) | +22 a +10 m | fond large au bord du torrent, cascade | zone ouverte | **pont R1** et son levier |
| Echelle et rive haute | +10 a +22 m | montee raide courte, puis **terrasse** | loups | echelle (deux pans) |
| Corniches | +22 a +40 m | **corniches** sur le vide, 2 ou 3 replats de combat, vue sur les pres | loups en surplomb | chute volontaire et son retour, coffre d'equipement, **monte-charge R2** |
| Carriere | +40 a +60 m | grandes **terrasses** taillees, eboulis, etais | taupes et loups | rythme actuel |
| Alpha | replat | arene ronde brisee, dos a la paroi | Loup alpha | manivelle, **nacelle R3** |
| Grotte | +60 m | entree visible depuis le bas | aucun | entree (l'interieur releve des zones souterraines) |

## Methode
- Copie de travail de `L_C2_Region` (carte source intacte) ; seule la partie montagne est refaite.
- Terrain continu comme C2a, mais avec des traces redessines par etape (contours a la main, passages courts) : l'elargissement automatique seul laisserait les couloirs reconnaissables.
- Pont, echelle, monte-charge, nacelle et cable : objets poses sur le terrain (un terrain ne fait pas de surplomb).
- Gameplay : memes acteurs et memes identifiants (fontaines, raccourcis, coffres, ennemis), deplaces avec leur zone.
- Controles avant livraison : sol sans trou, pentes praticables, aucun raccourci contournable, navigation des ennemis comparee a la carte actuelle.

## Points a surveiller
- Lacets des corniches : deux etages proches demandent une paroi franche entre eux, sinon on passe de l'un a l'autre.
- Monte-charge et nacelle : leurs stations haute et basse doivent rester exactement au sol.
- Vue lointaine : les parois de la gorge ne doivent pas cacher tout le sommet.
- L'habillage actuel de la montagne (SM_Montagne_*) devra etre refait avec le nouveau relief.
