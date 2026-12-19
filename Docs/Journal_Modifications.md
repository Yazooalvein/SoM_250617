# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- SESSION-Economie + SESSION-LoreDeites -- DESIGN

#### Economie -- DESIGN valide Nico (Economy_Drops.md section 10)
- Courbe de niveau hero 50 x N^1.8 (remplace 100 x 1.5^(N-1)) : niveau 10 fin acte 1 (8 en sautant des mobs), 20 acte 2, 40 acte 3, 55-60 fin de jeu ; fin acte 1 = Eveil complet a l'ilot (C3), Boss2 ~ niveau 7-8
- Essence rare par construction : budget acte 1 ~9 500 pour ~11 200 de depenses (niveau / forge / Lumina-Luna) ; Fragments d'Essence (drop rare ~10% + marchand 1 PO = 2 Essence, stock limite)
- Forge a ~50% du cout du niveau hero, plafond d'arme 3/5/6/7-9 par acte ; lot C2 = 2 de chaque, drop 20% ; purge 25% / 100% du cout du niveau hero ; Boss1 niveau 5
- Docs : Economy_Drops, Items_Design, Zones_C2, SaveSystem, Stats_Progression, Decisions, Dettes

#### Deites -- DESIGN valide Nico (Magic_Progression.md)
- 5 niveaux de deite narratifs et gratuits ; l'Essence paie les noeuds (3 par palier, 1 ultime, 40% du cout du niveau hero attendu)
- Communion = quetes liees aux gens du monde (pas de rituels fixes) ; Gnome apparait narrativement avec le Colosse, rien de jouable a l'acte 1
- Armes : toutes montent niveau 8 (composants rares) ; niveau 9 = Arme Mana, composants limites lies au lore
- Docs : Magic_Progression, Weapons_Progression, Lore_ShadowOfMana, Roadmap, Decisions, Dettes

#### Dettes restantes
- Appliquer le calibrage (level-up, purge, Fragments, DT_Prog_*) -> SYS-Items / SYS-ZoneLevel ; composants armes 7-9 et quetes de communion -> sessions lore / ZonesA2+

#### Etat final
Phase 0 design terminee ; prochain : SYS-FixSaveFontaines puis greybox MAP-VillageExit.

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

