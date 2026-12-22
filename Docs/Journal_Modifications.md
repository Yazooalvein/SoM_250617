# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 22/12/2026 -- ART-Fontaines : fontaine corrompue / sacree + transition d'activation -- VALIDE (Nico)

#### Assets
- `SM_Prop_FontaineCorrompue` / `SM_Prop_FontaineSacree` (images de Nico, Qwen + TRELLIS essai 100, 12 000 tris, 1,50 m), vasques alignees ; `SM_FontaineJets`, `SM_FontaineEclats` ; `M_Fontaine`, `M_FontaineEau`, `M_FontaineEclats` (/Game/Art/Props).
- Bug resolu : corrompue noire -> cause : normales du bake a l'envers (37 %, faces retournees du maillage TRELLIS) -> fix : normale plate + AO relevee (retouche hors `prop_chain.sh`).

#### En jeu -- BP_Fountain_Actor / BP_FountainComponent
- 1re activation : transition 2,5 s (4,5 s jugee trop lente, avance du temps x1,8 au Tick ; veines, front dore, eau, eclats, lumiere violette -> doree) ; rechargement : etat sacre direct (`ShowSacred`).
- Overlap ne change plus la lumiere (dette "remise a 500 bleu" resolue).
- PIE auto L_Boss1Test (interaction par script, save restauree ensuite) : transition complete, fontaine activee. Valide par Nico.

#### Dettes restantes
- Rechargement teste en jeu par Nico (la fontaine reste activee) ; liseret et lumiere discrets en plein jour ; eau stylisee -> Dettes.md

#### Etat final
Toutes les fontaines du jeu ont leur mesh et leur animation d'activation.

### 22/12/2026 -- SYS-WeaponXP : sauvegarde de l'XP + bouton "Charger la derniere sauvegarde" -- VALIDE EN JEU (Nico)

#### Test de Nico
- XP d'arme (anneau HUD + page Armes) : montee OK a l'oeil ; test de sauvegarde / rechargement confirme.

#### Correctif -- XP non ecrite apres un combat
- Bug resolu : un coup ne declenchait aucune sauvegarde (XP perdue en quittant) -> cause : GrantWeaponXP n'appelait pas AutoSave -> fix : timer "FlushSave" de 5 s (pose s'il n'est pas actif) -> GameMode.AutoSave (BP_WeaponProgressComponent).
- PIE auto : fichier .sav inchange juste apres la touche, reecrit 7 s apres.

#### Outil de test -- page Reglages du menu
- UI_Pg_Settings : bouton "Charger la derniere sauvegarde" -> GameMode.LoadGame + ApplyLoadedSave + fermeture du menu ("Aucune sauvegarde" sinon). En PIE direct la save n'est PAS chargee au lancement (seulement via Reprendre au menu principal).

#### Dettes restantes
- Charger avant tout repos en PIE direct : sinon la fontaine ecrase la save avec un etat vierge -> SYS-FountainTravel (chargement a l'entree de carte)
- Bouton a garder ou retirer du jeu final ; navigation manette non testee -> UI-GameMenu

#### Etat final
L'XP d'arme s'ecrit sur disque au plus 5 s apres une touche et se recharge depuis le menu.

