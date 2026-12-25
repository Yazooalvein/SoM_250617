# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 25/12/2026 -- ENEMY-Mountain + fusion C2a / C2b (L_C2_Region) -- PIE AUTO OK ; validation en jeu a faire

#### Mobs de la montagne -- PIE AUTO OK
- BP_Enemy_Loup (morsure, bond, hurlement de meute), BP_Enemy_Blob (saut, crachat, dedoublement a 50 % PV ; clone sans essence ni butin), BP_Enemy_Taupe (double griffe, jet de terre, roulade, poise)
- BP_AttackMoveComponent (bond et charge reutilisables), ABP / montages dans Art/Mobs, DT_Prog_Loup / Blob / Taupe, materiaux Mat_CrocLoup / GeleeBlob / GriffeTaupe + lignes DT_EnemyDrops
- Spawners de test dans L_MobsTest ; butin non verifie en jeu

#### Greybox C2b
- Trous du chemin combles (raccords plats), props au sol en bosquets, falaises sans blocs suspendus, props V2 par petites touches, vrais mobs
- Bug resolu : trous au bord des paliers (bout de pan carre contre disque) ; blocs suspendus (tranche sautee puis empilement repris)

#### Carte fusionnee /Game/Maps/L_C2_Region (Outils/fusion_c2.py ; la relancer ecrase les retouches a la main)
- Tunnel en lacets de la sortie de la Mante (-30 m) au pre de C2b (+6 m) ; plaine SM_Plaine_C2 ; montagne SM_Montagne_C2 generee autour du trace
- Retour Nico (1er essai) : C2b en contrebas, montagne 2 km derriere -> corrige ; "pas mal"
- Bug resolu : navmesh absent apres generation par script -> recharger la carte, RebuildNavigation, verifier les chemins avant d'enregistrer
- Scripts : sols, passages, chemin de navigation sortie Mante -> pre OK ; montee non parcourue en jeu

#### Dettes restantes
- Materiaux montagne / falaises / prairie (session design), porte apres la Mante, sauvegarde / mort sur la nouvelle carte, Loup alpha (voir Dettes.md)

#### Etat final
C2a et C2b reunis sur une carte, mobs de C2b jouables ; a valider en jeu.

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
