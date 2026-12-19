# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 19/12/2026 -- MAP-DesignRules (cadre de level design, mesures du heros) -- DESIGN

#### Level design facon Dark Souls -- DESIGN valide Nico
- Une carte par region (C2a, C2b) ; verticalite par pentes, escaliers, echelles, ascenseurs ; raccourcis nes de la magie prevus en v2 ; teleportation entre fontaines limitee a la region (voyage global = Flammy) ; a chaque fontaine on voit la suite sans pouvoir y aller directement
- Docs : Level_Design_DS.md (nouveau), Zones_C2, Roadmap (MAP-DesignRules, SESSION-ZonesA2, SYS-Shortcuts, SYS-FountainTravel regional, COMBAT-MovementFeel), Dettes, Decisions

#### Mesures du heros
- Capsule 35 x 90, vitesse 750 cm/s fixe, saut ~25 cm (350 / gravite 2.5), marche 45 cm, pente 44.8 degres, camera bras 350 / FOV 90, lock-on 1200
- Roulade 459 cm en 1.0 s ; dash aerien 886 cm en 0.97 s (gravite coupee, invincible) ; double saut / saut mural = restes du modele de plateforme
- Decisions : deplacements trop legers (cible DS3 / Elden Ring), saut garde, dash aerien retire du kit de depart (futur pouvoir d'Ombre), double saut et saut mural ecartes

#### Dettes restantes
- COMBAT-MovementFeel avant le greybox ; SESSION-ZonesA2, SYS-Shortcuts, SYS-FountainTravel ; nettoyage du saut mural ; mecanisme des raccourcis magiques

#### Etat final
Cadre de level design pose et mesures relevees ; aucun Blueprint modifie dans cette partie de la session.

### 19/12/2026 -- SYS-FixSaveFontaines -- VALIDE PIE

#### Fontaines activees -- VALIDE PIE (Nico, 19/12/2026)
- BP_WorldStateComponent : ActivatedFountainIDs + MarkFountainActivated / IsFountainActivated / GetActivatedFountains, sauvegarde cumulative dans SaveGame.ActivatedFountains
- GameMode : ActivateFountain appelle MarkFountainActivated avant CollectSaveData ; CollectSaveData n'ajoute plus rien a ActivatedFountains
- BP_FountainComponent : BPI_Saveable retire, RefreshFromWorldState (BeginPlay + OnGameLoaded), LightUp factorise
- Bug resolu : BP_FountainComponent.LoadData n'etait jamais appele (composant sur la fontaine, GetComponentsByInterface cherche sur le heros) -> fontaine activee comme neuve apres Continue ; cause = interface hors perimetre, fix = etat lu dans le WorldState
- Bug resolu : la save ne gardait que la derniere fontaine (CollectSaveData recree la save) ; fix = liste cumulative dans le WorldState

#### Armes de depart -- VALIDE PIE
- BP_InventoryComponent.ReceiveBeginPlay : AddWeapon("Sword_01") ; liste du Details panel de HC videe ; 2HSword_01 retiree du depart (a debloquer plus tard)

#### Dettes restantes
- SYS-FountainTravel : teleportation entre fontaines d'une meme zone, a concevoir (zone, positions, UI, regles) -> avant MAP-VillageExit si plusieurs fontaines
- Mecanisme de deblocage de 2HSword_01 ; lumiere de BP_Fountain_Actor remise a 500 bleu par EndOverlap ; CurrentSlotName = SaveSlotName fragile (voir Dettes.md)

#### Etat final
Les fontaines activees se cumulent et survivent a Continue et a la mort ; la nouvelle partie demarre avec Sword_01 seule. Fiches, SaveSystem, Decisions, Dettes, Roadmap mises a jour.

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

