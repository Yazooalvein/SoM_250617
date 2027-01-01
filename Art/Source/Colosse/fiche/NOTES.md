# Colosse -- fiche (01/01/2027)

Consignes Nico : humain surnomme Colosse, plus grand que le heros sans etre un geant (viser ~1,2 x) ; sans les plumes pour le moment.
Garcon Loup : planche `../../GarconLoup/fiche/00_planche_nico.png` suffisante, apres le Colosse.

## Pieces (couche, du corps vers l'exterieur)
1. Corps + tete (tete generee a part : bandeau rouge, deux petites tresses)
2. Souple : pantalon bouffant, tunique sans manches, pagne rouge
3. Basques a lisere or, ceinture + corde blanche, sangles croisees
4. Rigide : bottes + jambieres, brassards (droit : corde verte + anneaux ; gauche : bande bleue), epauliere doree (droite)

## Fait
- 01_* vues decoupees, 05_* vues sans plumes (`compose.py`), 02_profilD (profil droit genere)
- 06_base / 07_argile_ref (corps), 08_tete_recadree / 09_tete_argile_ref (tete)
- 10_corps_argile_*, 11_tete_argile_* : tours 8 angles
- Retouche : `edit.sh` (ComfyUI deja lance)

## 3D corps + tete (01/01, en attente de Nico)
- gen : `pixal.sh` AU PREMIER PLAN (les taches de fond sont tuees quand la RAM manque) -> 14_corps.glb, 14_tete.glb
- greffe : `Pipeline/Blender/fiche_greffe.py` avec MENTON=0.126 TETE_H=0.19 TETE_DESSUS=0.0148 COUPE_TETE=0.147 COUPE_CORPS=0.126 FICHE_BRUT=1 FICHE_SANS_RETOUCHE=1 -> greffe/Hero_fiche.blend (noms "Hero" conserves par le script), apercus 16_*.png
- A corriger : raccord dechiquete a la base du cou ; bout des tresses coupe
- Ensuite : squelette + poses de test (fiche_rig.sh), puis une image par piece

## Habille (01/01)
- `pieces.sh` (images), `gen_piece.sh <piece>` (profils + Pixal3D, UNE piece par commande), `habille.sh` -> habille/colosse.blend, planche.png, poses.png
- Rig : variables `EPAULE_X=0.19 POIGNET_X=0.50 BRAS_Z=1.47,1.465,1.41,1.35 SANS_DOIGTS=1` + celles de `greffe.sh`, puis Pipeline/Blender/fiche_rig.sh
- Restent : percees de la tunique aux flancs, brassards (anneaux), teinte du cou, texture unique, import UE (echelle ~1.2 x heros)
