# Acte 1 -- du village nain au port du village du sable (25/12/2026)

Statut : **valide par Nico (25/12), greybox simple genere** (Outils/greybox_acte1.py -> /Game/Maps/Test/L_C3, L_C4a, L_C4b, L_C5_Greybox), a parcourir. Premier habillage (25/12) : Outils/habillage_acte1.py -> L_..._Habille (copies ; textures calculees provisoires, Art/Pipeline/auto/night/ground_proc.py). Schema : Acte1_Sortie_Plan.svg / .png.
Detaille Continent_Sud_Plan.md (tailles, niveaux, paysage). Principes : Level_Design_DS.md. Point de depart : le Jewel (boss 3) est mort, la sortie ouest du village est ouverte.

## Rythme general
| Carte | Chemin | Niveaux | Fontaines | Boss | Raccourcis | Role |
|---|---|---|---|---|---|---|
| C3 Flanc ouest du volcan | ~900 m | 14-17 | 1 | aucun | 2 | sortie a l'air libre, grand detour |
| C4a Canyon des sables | ~700 m | 17-19 | 1 | facultatif (scorpion) | 1 | transition, choix haut / bas |
| C4b Desert | ~700 m | 19-23 | 1 | capitaine imperial | 1 | orientation, l'Empire entre en scene |
| C5 Village du sable et port | ~400 m | 23-25 | 1 | aucun | 0 | respiration, depart |

## Regles decidees par Nico (25/12/2026)
- **Une seule fontaine par carte** (cote punitif facon DS). Pas de fontaine d'arene apres le capitaine.
- **Forge du garcon loup a la fontaine**, sans lieu dedie.
- **Air legerement epais** sur C3 et C4a : la vue lointaine est cachee.
- **Arbre Mana** : revele au belvedere de C4a, en piteux etat ; il domine toute la carte du jeu (tous les continents).
- Valides : porte du volcan fermee, canyon, poste imperial.

## C3 -- Flanc ouest du volcan (600 x 550 m)
Idee : sortir de dix niveaux sous terre face a la mer, sans vue lointaine (cendres). La lave barre la route directe ; on passe par la mer.
1. Sortie du tunnel en balcon sur la mer (point de reprise, sans fontaine). Le lointain est noye de cendres.
2. Pente de cendre (**seule fontaine**) : chauves-souris, blobs de lave.
3. Foret brulee : lezard de braise. La coulee barre le nord.
4. Detour par le littoral : plage noire, corniche.
5. Refuge abandonne. **R1** : pont de basalte vers la foret.
6. Facultatif : grotte aux materiaux.
7. Porte du domaine du volcan, fermee : on voit l'interieur (acte 2).
8. Corniche nord : **R2** echelle vers le refuge, puis sortie.

## C4a -- Canyon des sables (500 x 450 m)
Idee : une boucle a deux voies autour d'un piton rocheux.
1. Descente, la roche devient ocre. 2. Abri (fontaine).
3. Voie haute : arches, vue, loups maigres. 4. Voie basse : gorge, scorpions. L'une ou l'autre suffit.
5. Oasis seche : jonction ; **R1** treuil vers l'abri.
6. Facultatif : nid du scorpion geant. 7. Belvedere : l'air s'eclaircit. **Premiere vue de l'Arbre Mana** au nord ; desert, poste, capitale.

## C4b -- Desert (550 x 400 m)
Idee : se reperer aux mats et aux ruines ; le poste se voit depuis l'oasis mais ne s'ouvre pas de face.
1. Dunes. 2. Caravane (**fontaine**), premiers soldats. 3. Oasis, palissade en vue.
4. et 5. Facultatifs : puits asseche, ruines (lore de la Grande Guerre).
6. Poste avance, entree par la breche ; **R1** porte arriere vers l'oasis.
7. **Boss 4 : capitaine imperial** (premier boss humain, parades et esquives). Il detient le sceau d'embarquement.
8. Route de la cote.

## C5 -- Village du sable et port (500 x 350 m)
Idee : la premiere vraie pause depuis le village nain.
1. Arrivee au coucher du soleil. 2. Porte tenue par l'Empire. 3. Place (fontaine).
4. Marchand. 5. Maison de repos (scene du groupe).
6. Facultatif : entrepot imperial. 7. Quais : embarquement avec le sceau du capitaine.

Hors de ce plan : traversee, naufrage, temple d'Ombre, port de la Lune.

## Ce que ca demande a produire
- Ennemis nouveaux : lezard de braise, scorpion (+ geant), soldat imperial, capitaine. Variantes : blob de lave, loup maigre. Chauve-souris : art deja importe.
- Systemes nouveaux : lave qui blesse, PNJ de village (dialogue, marchand), forge dans le menu de fontaine, brouillard par carte, Arbre Mana en maillage d'horizon, objet cle (sceau).
- Changements de carte : C3 -> C4 -> C5 (le voyage entre fontaines reste limite a la region).

## Encore ouvert
1. Compagnons visibles en jeu, ou seulement aux haltes ? (plus tard)
2. Retour a pied au village nain depuis C3 ?
3. Un boss en C3 : pas pour le moment.
