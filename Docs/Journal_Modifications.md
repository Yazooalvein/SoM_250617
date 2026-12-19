# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- DESIGN-Items (objets, inventaire, consommables) -- DESIGN

#### Inventaire -- DESIGN valide Nico
- Consommables : 5 par type portes ; surplus au stockage de fontaine, refill auto ; materiaux pile 99 ; objets de quete sans limite (quetes secondaires prevues)
- Consommables C2 : Bonbon, Noix, Herbe (C2a) ; Miel, Plante (C2b) ; materiaux placeholders par palier
- Quickslots sort-ou-objet, Fl. Bas = changer de page (2 pages) ; usage interrompu par un coup, cooldown 1 s
- Docs : Items_Design.md (nouveau), Economy_Drops.md (5 au lieu de 9), Input_Architecture.md, Decisions, Roadmap, Index

#### Dettes restantes
- Noms definitifs -> session Lore ; quantites forge et prix -> SESSION-Economie

#### Etat final
DESIGN-Items termine ; design restant : SESSION-Economie, SESSION-LoreDeites.

### 19/12/2026 -- SESSION-ArmesMana (progression des armes) -- DESIGN

#### Progression -- DESIGN valide Nico
- 9 niveaux, carac a chaque niveau, passive au choix (2-3) aux niveaux pairs ; forge = niveau+1 (narration + composants)
- C2 : 5 armes (epee, hache, arc, fouet, javelot), plafond niveau 3 (Boss1 -> 1->2, Boss2 -> 2->3) ; fouet en coffre zone 4, javelot en coffre zone 5
- XP = formule magie (9 - niveau % par coup) ; materiaux : lot commun, rares de mobs jusqu'au niveau 6, sanctuaires de deite pour 7-9
- Docs : Weapons_Progression.md section 5, Zones_C2.md, Decisions.md, Roadmap, Index

#### Dettes restantes
- Liste complete des 7-10 armes -> session dediee ; noms/quantites de materiaux -> SESSION-Economie

#### Etat final
SESSION-ArmesMana terminee ; design restant : DESIGN-Items, SESSION-Economie, SESSION-LoreDeites.

### 19/12/2026 -- SESSION-ZonesA1 (design des 6 zones C2) -- DESIGN

#### Zones et fontaines -- DESIGN valide Nico
- 6 zones : C2a (sortie du village, fosse/couloir, arene Mante), C2b (pied des monts, mines, arene Boss2) ; hub village des Gnomes (forge) entre mines et arene Boss2
- Fontaines de zone F1-F5 + fontaine d'arene qui apparait apres la victoire du boss
- Hache en zone 2 ; arc pose a cote de la forge pour les tests (provenance reelle = lore)
- Detail : Docs/Architecture/Zones_C2.md ; decision dans Decisions.md

#### Eveil d'Ombre -- DESIGN
- Etape 1 : mort face au Boss2, ramene par la Corruption ; etape 2 (C3) : temple intermediaire d'Ombre sur l'ilot du trajet bateau village du sable <-> village de la Lune
- Lore, Roadmap et Index mis a jour

#### Etat final
SESSION-ZonesA1 terminee ; prochain : greybox MAP-VillageExit apres SYS-FixSaveFontaines, puis SESSION-ArmesMana.
