# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 22/12/2026 -- MAP-VillageExit-Plaine : habillage "plaine aeree" de la copie Habille -- TESTE (Nico) ; report dans l'original reporte a plus tard
- Retour de Nico sur l'habillage du 21/12 : trop charge (surtout le chemin principal), vide hors zone ; demande : terrain visible inaccessible, montagne de Gnome a l'horizon, chemin continu, bordure discrete, pas de chute hors limites.
- L_C2a_VillageExit_Habille : PCG desactive ; terrain vallonne + montagne (GeometryScript, sans collision, /Game/Art/Horizon), brume ; decor clairseme ; chemin en terre F1 -> F2 (tous les Greybox/Sols en herbe) ; bordure le long des murs ; 13 barrieres invisibles ajoutees (controle par balayage, pas de test PIE).
- Bug resolu : plantage editeur (assert NumUVs > 0) -> mesh GeometryScript cree sans UV -> uv0 ajoutes.
- Scripts relancables : Art/Pipeline/auto/ue/mk_plaine.py puis mk_chemin.py. Original L_C2a_VillageExit intact.

### 22/12/2026 -- Bouton "Utiliser" dans la page Objets -- VALIDE (Nico)
- UI_ItemRow : Btn_Use (consommables portes) -> OnUse ; UI_Pg_Items : BP_QuickUseComponent.UseItem (meme point d'usage que le radial), message Txt_Msg.
- Bug corrige : Fragment d'Essence consomme sans effet -> cause : EssenceGain absent d'ApplyItemEffect -> fix : ajoute (radial et menu).

### 22/12/2026 -- Lisibilite page Objets et radial Objets -- VALIDE (Nico, commit demande)
- Page Objets : noms et quantites fonces.
- Radial : quantite sur chaque case (onglet Objets) ; texte central agrandi (Roboto, police propre au radial, DT_HUD_RichTextStyle inchange) ; "Quantite" retiree du centre.

