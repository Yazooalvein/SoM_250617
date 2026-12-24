# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 24/12/2026 -- MAP-Mountain : plan du pied des monts (C2b) -- DESIGN (valide Nico)

#### Carte (Architecture/Zones_C2b_Plans.md + Zones_C2b_Plan.svg)
- Plus grande que C2a, +60 m : pres, gorge sinueuse, ravin + pont-levis, corniches, carriere, grotte
- Une seule fontaine (F1, arrivee) ; F2 supprimee
- R1 pont-levis ; R2 monte-charge tete du pont <-> debut de carriere ; R3 nacelle gorge <-> fin de carriere (manivelle)
- Loup alpha facultatif : mort definitive, lache la manivelle et un croc pour la Hache
- Niche des corniches : coffre d'equipement -> nouveau jalon SYS-Equipment (a designer)

#### Dettes restantes (si applicable)
- Destination de la grotte (Mines ou village) : a decider

#### Etat final
Plan pret pour le greybox ; aucun asset modifie.

### 24/12/2026 -- ENEMY-MiniBoss : Grand Lapyn (facultatif, haut de L_C2a_VillageExit) -- VALIDE (Nico, "ca me semble bien")

#### Ennemi
- BP_Enemy_GrandLapyn (enfant de BP_Enemy_Lapyn, x3) + BP_EnemyPatternComponent / BT_Enemy_Patterns ; DT_Prog_GrandLapyn niveau 5 (140 PV, Attaque 12, 150 Essence)
- Croc (0-300) : degats au contact reduits par la garde, poison applique meme si bloque ; l'invincibilite de la roulade l'evite
- Saut (250-1200) : bond sur le heros, onde a l'atterrissage, imblocable, a esquiver
- Mort definitive sauvegardee (MiniBoss_GrandLapyn), "Croc venimeux" (Mat_CrocVenimeux, epee niveau 5) direct dans l'inventaire
- Remplace Spawn_MiniBossFacultatif_PLACEHOLDER (qui faisait apparaitre un Sporgnon niveau 4)
- Bug resolu : saut trop court -> GravityScale 2.5 et freinage en l'air herites ; montee calculee avec GetGravityZ, freinage mis a 0 sur cet ennemi

#### Tests
- PIE par script : morsure avec / sans garde, poison, saut 4 directions + esquive, mort + butin, remise a zero (appel direct), enchainement par l'IA

#### Dettes restantes
- Le mini-boss reste parfois fige -> jalon reactions mobs / boss
- Saut du Boss1 probablement trop court (meme calcul, non mesure) -> ENEMY-

#### Etat final
C2a a son mini-boss facultatif ; pas de son ni d'effet visuel dedie.

### 24/12/2026 -- MAP-Mantis : effondrement, arene de la Mante, sortie -- VALIDE (Nico, "bien pour le moment")

#### Carte
- L_C2a_VillageExit = l'ancienne copie habillee (carte canonique) ; greybox -> Test/L_C2a_VillageExit_Greybox
- Menu : GameInstance.GameplayMap = L_C2a_VillageExit
- Plus de fontaine au depart : PlayerStart = point de respawn ; F2 = premiere fontaine
- F2 : BP_CollapseFloor "Activer" -> fondu, heros teleporte dans l'arene sous la zone (40 x 40 m, blocs), fontaine corrompue, Pretresse
- Sortie : porte verrouillee tant que la Mante vit ; squelette + hache 1H devant (ramassable apres la victoire)
- Mante x1.4 ; hache, epee 2M et forge de test retirees

#### Systemes
- BP_Fountain_Actor : bShowWhileLocked (corrompue, sans invite) ; BP_Shortcut_Base et BP_WeaponPickup : RequiredBossID
- Sauvegarde creee des la nouvelle partie (GameMode.CreateInitialSave), radial debloque a ce moment
- Bug resolu : mort a un coup du seuil (PV relus apres SetStatValue puis degats soustraits une 2e fois) -> HC.ReceiveDamage teste PV <= 0
- Bug resolu : effondrement non persiste avant la 1re fontaine (aucune save) -> CreateInitialSave

#### Tests
- PIE par script : chute, rechargement, mort en surface, combat (plancher 1 PV, soin), fontaine, porte, hache
- Non teste : message de la porte actionnee trop tot, "Reprendre" depuis le menu ; rendu de la sortie non controle a l'image

#### Etat final
Map Mante complete cote gameplay. A terme : toute la zone en caverne, le couloir de sortie remonte vers la surface (pas une rampe pure) par une sorte d'eboulement cote C2b.
