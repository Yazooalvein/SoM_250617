# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 22/12/2026 -- Lisibilite page Objets et radial Objets -- VALIDE (Nico, commit demande)
- Page Objets : noms et quantites fonces.
- Radial : quantite sur chaque case (onglet Objets) ; texte central agrandi (Roboto, police propre au radial, DT_HUD_RichTextStyle inchange) ; "Quantite" retiree du centre.

### 22/12/2026 -- Retours de playtest : butin, ramassage, onglets Objets, spores -- VALIDE (Nico)
- Butin : un seul tirage par ennemi (RollDrops), chaque ligne de DT_EnemyDrops garde sa chance.
- Ramassage : BP_ItemDrop implemente BPI_Interactable ; texte "Ramasser" (UI_PickupPrompt) a portee ; plus de ramassage au contact.
- Page Objets : onglets Tous / Consommables / Composants / Quete (filtre sur DT_Item.Category), "Aucun objet" si vide.
- Sporgnon : spores cooldown 6 -> 12 s, portee 230-600 -> 230-450.
- Page Objets : descriptions foncees (UI_ItemRow).

### 22/12/2026 -- SYS-LevelUp + SYS-FountainTravel + SYS-ZoneLevel (reste) + menu Personnage -- VALIDE (Nico)

#### SYS-LevelUp
- BP_ProgressionComponent (heros, BPI_Saveable) : LevelUp (point d'entree unique), RefreshStats (stats derivees), ApplyDefense ; DT_HeroLevel 1-10 (cout 50 x N^1.8) ; 2 points par niveau (+5 PV / Endurance / Mana, +1 Attaque / Defense).
- Nouvelle stat Defense (base 5) : seule la part au-dessus de 5 reduit les degats recus. Magie / Resistance / Vitesse non proposees (aucun effet).
- Menu de fontaine -> UI_LevelUp, en deux temps (retour de Nico) : "Monter au niveau N" (LevelUp : Essence, gains automatiques affiches, +2 points en reserve, repos) puis repartition (SpendPoints, "Valider les points") ; UnspentPoints sauvegarde. Le bouton "Monter de niveau" du menu de fontaine vaut repos des le clic (retour de Nico).
- Page Statistiques du menu : ajout Niveau (+ points en reserve), Attaque, Defense, Critique.
- Menu : page Resume (UI_Pg_Home) supprimee, ouverture sur l'onglet "Personnage" qui reprend tout (arme, deite) ; LB / RB actifs des l'ouverture.
- Bug corrige : Retour depuis un onglet fermait le menu (et ne faisait rien depuis la liste) -> cause : fermeture branchee dans la meme condition que ShowHome (HandleBack) -> fix : branche else.
- Bug corrige : Essence du heros jamais sauvegardee -> cause : SaveData / LoadData sur l'AttributeSet (pas un composant) -> fix : ecriture / lecture par BP_ProgressionComponent.

#### SYS-FountainTravel
- DT_Fountains (region, nom) ; GameMode.TravelToFountain (refus si un ennemi a HasAggro ; voyage = repos) ; UI_FountainTravel + UI_TravelRow.
- Save chargee a chaque entree de carte ; SaveGame.LastFountainMap : le heros n'est deplace que si sa fontaine est sur la carte, et une autosave ne remplace plus le point de reprise par une fontaine d'une autre carte.
- Arrivee (voyage, mort, chargement) : heros et camera tournes vers la fontaine (avant : camera ecrasee contre le heros).

#### SYS-ZoneLevel (reste)
- EssenceDrop = cout du niveau / 12 : standard 4 / 15 / 30, Lapyn (x0.55) 2 / 8 / 17. Boss1 inchange (500).
- Garde : absorption selon niveau heros - niveau attaquant (BP_BlockComponent.GetLevelDelta ; HeroLevel provisoire supprime).

#### Tests PIE auto (L_C2a_VillageExit_Habille, save restauree)
- Niveaux achetes, refus sans Essence, rechargement identique ; voyage, refus en combat, entree de carte (meme / autre carte) ; delta de niveau et degats.
- Non testes : mort puis reapparition, Reprendre depuis le menu principal, manette.

