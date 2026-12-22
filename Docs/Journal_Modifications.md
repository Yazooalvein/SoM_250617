# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 22/12/2026 -- Bouton "Utiliser" dans la page Objets -- VALIDE (Nico)
- UI_ItemRow : Btn_Use (consommables portes) -> OnUse ; UI_Pg_Items : BP_QuickUseComponent.UseItem (meme point d'usage que le radial), message Txt_Msg.
- Bug corrige : Fragment d'Essence consomme sans effet -> cause : EssenceGain absent d'ApplyItemEffect -> fix : ajoute (radial et menu).

### 22/12/2026 -- Lisibilite page Objets et radial Objets -- VALIDE (Nico, commit demande)
- Page Objets : noms et quantites fonces.
- Radial : quantite sur chaque case (onglet Objets) ; texte central agrandi (Roboto, police propre au radial, DT_HUD_RichTextStyle inchange) ; "Quantite" retiree du centre.

### 22/12/2026 -- Retours de playtest : butin, ramassage, onglets Objets, spores -- VALIDE (Nico)
- Butin : un seul tirage par ennemi (RollDrops), chaque ligne de DT_EnemyDrops garde sa chance.
- Ramassage : BP_ItemDrop implemente BPI_Interactable ; texte "Ramasser" (UI_PickupPrompt) a portee ; plus de ramassage au contact.
- Page Objets : onglets Tous / Consommables / Composants / Quete (filtre sur DT_Item.Category), "Aucun objet" si vide.
- Sporgnon : spores cooldown 6 -> 12 s, portee 230-600 -> 230-450.
- Page Objets : descriptions foncees (UI_ItemRow).

