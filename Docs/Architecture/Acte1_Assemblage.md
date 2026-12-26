# Acte 1 -- relier C2 a C5 en un seul monde (25/12/2026)

Statut : **monde continu (26/12)**, a valider en jeu : `/Game/Maps/L_Monde_Acte1` + `/Game/Maps/Monde_Acte1/SL_*` (Outils/continent.py ; schema Acte1_Monde_v2.svg). Un seul terrain (cote, biomes fondus, volcan soude aux Monts), ascenseur interieur puis alcove, desert (C4bR) et port (L_C5_Organique) reduits. **La suite de ce document decrit le premier assemblage (abandonne).** Souterrains pas encore refaits.

## Methode proposee : un monde, un sous-niveau par region
- Une carte maitresse `L_Acte1_Monde` : ciel, soleil, mer, volcan, Arbre Mana, horizon (poses une seule fois).
- Un sous-niveau par region (C2 = L_C2_Region actuelle, C3, C4a, C4b, C5), place a sa position, charge et decharge pendant le jeu (Level Streaming). Les liaisons servent de sas : on charge la suite sans ecran de chargement.
- Pour le joueur : une seule map continue. Pour nous : chaque region reste modifiable et regenerable seule.
- Ecarte : tout fusionner dans un seul niveau (plus de 8 000 acteurs charges en permanence, editeur deja a ~9 Go) ; World Partition (decoupage automatique, mal adapte a nos cartes generees par script et a la sauvegarde actuelle).

## Positions (metres ; est / nord / hauteur, repere de L_C2_Region)
| Region | Decalage | Entree | Sortie |
|---|---|---|---|
| C3 | -528 / 565 / 0 | -98 / 610 / 30 | -238 / 1113 / 30 |
| C4a | -588 / 1138 / 0 | -238 / 1163 / 34 | -358 / 1586 / 40 |
| C4b | -837 / 1728 / 0 | -358 / 1750 / 0 | -790 / 2101 / 0 |
| C5 | -1310 / 2095 / 0 | -840 / 2150 / 0 | quai |

Monde complet : environ 1,8 x 2,6 km.

## Liaisons a creer
| Liaison | De -> vers | Longueur | Denivele | Forme |
|---|---|---|---|---|
| L1 | village nain (sortie ouest, apres le Jewel) -> C3 | 163 m | 70 -> 30 m | tunnel qui descend, debouche sur le balcon |
| L2 | C3 -> C4a | 37 m | 30 -> 34 m | gorge |
| L3 | belvedere de C4a -> desert | 200 m | 40 -> 0 m | longue descente en lacets face a l'Arbre |
| L4 | desert -> village du sable | 80 m | 0 | route cotiere |

## Raccords a faire
1. **Montagne de C2** : son flanc ouest deborde sur l'emprise de C3 ; la regenerer pour qu'elle s'arrete avant.
2. **Mer** : un seul plan a -1,5 m ; les bords ouest de C4a et C4b deviennent des falaises ou des plages.
3. **Relief entre les regions** : raccorder les bords des terrains (aujourd'hui chacun s'arrete net).
4. **Ambiance** : une seule lumiere pour tout le monde ; brume (cendres, canyon) et couleur du soir (C5) changent par zone, en fondu dans les liaisons.
5. **Decor lointain** : un seul volcan et un seul Arbre Mana, caches par la brume jusqu'au belvedere.

## Code necessaire (jalon SYS-, avec design avant)
- Charger / decharger les regions aux liaisons.
- Sauvegarde : retenir la region de la derniere fontaine et la charger avant d'y placer le heros (mort, Continuer).
- Voyage entre fontaines : avec un seul monde, "limite a la region" devient un filtre sur la region de la fontaine (regle inchangee).
- Verifier que les ennemis, portes et raccourcis retrouvent leur etat quand une region se recharge.

## Ordre propose
1. Assemblage en blocs (FAIT) : L_Acte1_Monde + sous-niveaux + 4 liaisons + mer, pour parcourir d'un bout a l'autre.
2. Chargement des regions et sauvegarde (code).
3. Raccords de relief et d'ambiance, avec le jalon design.
