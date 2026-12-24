# Items_Design -- Objets, inventaire, consommables (DESIGN-Items, 19/12/2026)

Statut : DESIGN valide par Nico. Implementation : SYS-Items + UI-Inventory, SYS-Consumables. Complete Economy_Drops.md (sections 4-5 : valeurs de stock remplacees ici).

## Categories (DT_Item)

| Categorie | Porte | Stockage fontaine | Remarque |
|---|---|---|---|
| Consommable | **5 par type** | Oui, **refill auto** | Radial + quickslots + menu pause |
| Materiau de forge | pile 99 | Non | Lot commun par palier, toutes armes |
| Objet de quete | sans limite | Non | Non utilisable, non vendable, jamais perdu a la mort ; prevoir des quetes secondaires |
| Armes | hors inventaire | DiscoveredWeapons | Deja en place |

## Regles d'inventaire
- Max **5 unites par type** de consommable portees.
- Surplus (ramassage a 5/5, achats, drops) -> **stockage** (stock mondial, illimite, affichage "stock : N") accessible depuis les fontaines.
- **Refill auto** : a chaque interaction avec une fontaine, l'inventaire est remonte a 5 par type depuis le stockage.
- Mort : les consommables portes restent sur le heros (seule l'Essence est perdue).
- Ramassage a 5/5 : l'objet va au stockage (jamais perdu).

## Consommables C2 (noms provisoires -> session Lore)
- **C2a** : Bonbon (soin faible), Noix (soin moyen), Herbe (purge de statut).
- **C2b** : Miel (soin fort), Plante (mana).
- **Fragments d'Essence** (petit C2a, moyen C2b) : drop rare + marchand, Economy_Drops.md 10.4.
- **Hors C2** : Essence Purifiee (Corruption -15), Repas (buff de drop).

## Quickslots et radial
- 3 quickslots (Fl. Haut / Gauche / Droite) ; chaque emplacement = **sort ou objet** (generique).
- **Fl. Bas = un appui change de page** (cyclique). 2 pages (6 slots) pour C2. Point ouvert d'Input_Architecture resolu.
- Le radial garde sa page d'objets.
- Usage en combat : animation courte interrompue par un coup (objet consomme a la fin de l'animation) ; cooldown 1 s entre deux objets ; usage hors combat aussi via le menu pause.

## Materiaux de forge C2 (placeholders)
- Palier 1->2 (zones 1-2) : Poil de lapyn, Spore sechee, Dard de dardelle.
- Palier 2->3 (zones 4-5) : Croc de loup, Griffe de taupe, Gelee de blob.
- Palier 4->5 (acte 2) : Croc venimeux (Grand Lapyn, mini-boss facultatif C2a, 100 %, unique) ; recette a creer.
- Une forge consomme le lot de son palier (C2 : 2 de chaque, drop 20% par mob ; Economy_Drops.md 10.5). Lot identique pour toutes les armes (voir Weapons_Progression.md).

## DT_Item (structure proposee)
Champs : RowName, DisplayName, Categorie, Icone, Effet, Valeur, TaillePile (5 / 99 / sans limite), PrixPO, Description, Droppable. Les objets de quete portent un QuestId (quetes secondaires a venir).

## Points ouverts
- Noms definitifs (session Lore) ; quantites de forge et prix (SESSION-Economie).
- Journal de quetes (hors C2).

## Implementation (19/12/2026, SYS-Items + UI-Inventory)
- Fait : DT_Item (7 lignes C2a), DT_EnemyDrops, AddItem / RemoveItem / RefillFromStorage, BP_ItemDrop, page Objets, bouton Inventaire de la fontaine, save du delta (CarriedItems / StoredItems). Details : Journal du 19/12/2026 et Blueprints/BP_ItemDrop.md
- Ecarts : le surplus des materiaux va aussi au stock ; le refill se fait sur "Se reposer"
- Reste : usage / quickslots / radial (SYS-Consumables), marchand, forge, quetes

## Implementation SYS-Consumables (20/12/2026)
- Fait : usage reel via QuickUseComponent (Bonbon / Noix : HealHP ; RestoreMana pret pour la Plante), 0.6 s, annulable (coup / esquive / attaque), pas de deplacement pendant l'usage, icones d'objets du HUD ; details : Decisions.md (CONSOMMABLES) et Journal du 20/12/2026
- Finitions (24/12/2026) : bouton Utiliser, quantite et voile sur les raccourcis, purge de l'Herbe, AutoSave apres usage
- Reste : 2e page de raccourcis, Miel / Plante
