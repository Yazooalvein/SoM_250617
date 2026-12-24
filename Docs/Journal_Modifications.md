# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 25/12/2026 -- MAP-Mountain : greybox de test C2b + SYS-ShortcutLift -- PIE AUTO OK ; premier draft VALIDE (Nico)

#### Carte /Game/Maps/Test/L_C2b_Greybox (autonome, pas encore dans la carte C2 globale)
- Generee par Outils/greybox_c2b.py (relancer = carte refaite de zero, retouches a la main perdues)
- ~1030 m de chemin : approche a plat en prairie (~290 m), gorge, ravin, pont-levis, corniches, carriere, parvis, arene de boss de 36 m a l'entree de la grotte
- F1 au debut de la prairie ; 31 ennemis (Lapyn / Dardelle au depart, ensuite Lapyn et Sporgnon provisoires avec le modele fige du loup / blob / taupe) ; Boss2 = modele fige
- R1 pont-levis ; R2 monte-charge vertical rive haute <-> balcon de la carriere ; R3 nacelle parvis <-> clairiere de la prairie
- Falaises provisoires : Outils/mesh_falaise.py -> /Game/Art/Greybox (SM_Greybox_Falaise_A/B, M_Greybox_Falaise)

#### SYS-ShortcutLift (BP_Shortcut_Lift, enfant de BP_Shortcut_Base)
- Active depuis le haut, puis plateforme utilisable des deux stations (partir / appeler) ; bloqueurs invisibles quand la plateforme est absente
- R2 ~6 s ; R3 a 22 m/s (~9 s)
- Retours Nico : camera OK globalement, vitesse R3 bonne

#### Tests
- PIE par script : chemins (sol, marches, obstacles), apparition des ennemis, activation + trajets + appel des ascenseurs
- Non rejoue apres le passage de R3 a 22 m/s ; mort pendant un trajet et "Reprendre" non testes

#### Dettes restantes
- Barrieres de station visibles, props a affiner, mobs C2b jouables (voir Dettes.md)

#### Etat final
Premier draft de C2b jouable ; a affiner avant integration a la carte C2 globale.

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
