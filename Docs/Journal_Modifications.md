# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 25/12/2026 -- MAP-VillageGnome : greybox tunnel / village / Mines + niveau 25 -- VALIDE PIE (lieux et ascenseurs)

#### Greybox L_C2_Region (Outils/greybox_village.py) -- VALIDE PIE
- Arene du Gardien ouverte -> tunnel -> village troglodyte (F5, maisons, forge / arc) -> sortie ouest scellee (Boss_Jewel)
- Mines en 3 etages (-12 / -24 / -36 m) ; salle d'entree = descente + porte R1 (depuis l'etage B) + grand monte-charge (24 m)
- Ascenseur qui descend -> salle du Jewel (-58 m, Jewel Eater x3 sans BP, Fountain_C2_Jewel corrompue) ; pas de fontaine dans les Mines
- Montagne SM_Montagne_C2 regeneree au-dessus des interieurs ; navigation verifiee de l'arene a la salle du Jewel
- Retours Nico traites : rien a ciel ouvert ; raccourcis de meme niveau sans interet ; monte-charge dans la salle d'entree
- Retouche a la main sur la carte apres la derniere reconstruction de navigation : murs au bord du grand monte-charge

#### BP_Shortcut_Lift -- VALIDE PIE
- Bug resolu : heros a travers la plateforme -- cause : acteur sans tick, MoveComponentTo applique apres le mouvement du heros ; fix : Event Tick (2 cm d'ecart max sur les 4 ascenseurs)
- Bug resolu : grand monte-charge bloque -- cause : sol et plafond de la salle d'entree dans le puits ; fix : monte-charge hors de l'emprise
- Invites Monter / Descendre selon le sens reel du trajet

#### Niveau 25 (acte 1) -- NON TESTE
- BP_ProgressionComponent : plafond 25 ; DT_HeroLevel : lignes 11-25 (~54 000 Essence au total)

#### Design
- Plan des cartes de l'acte 1 (Docs/Architecture/Continent_Sud_Plan.md) ; decisions : magie acte 1 reservee a la Pretresse, garcon loup forgeron de fortune, PNJ accompagnateurs mis de cote

#### Dettes restantes
- Alerte VSM non-Nanite ; passage de niveau 11+ a verifier ; materiaux / habillage ; Gardien et Jewel sans BP

#### Etat final
Tout C2 existe en blocs sur L_C2_Region, parcours et ascenseurs valides par Nico.

### Greybox (Outils/greybox_village.py)
- L_C2_Region : fond de l'arene du Gardien ouvert, tunnel, village (F5, maisons, emplacements forge / arc / Gnome), Mines (boucle, F4, coffre provisoire, monte-charge, porte a sens unique, taupes / blobs / loups)
- Montagne SM_Montagne_C2 regeneree (cuvette du village) ; fusion_c2.py non relancee, retouches a la main conservees
- Chemins de navigation verifies de l'arene jusqu'a F4 et aux stations du monte-charge
- Bugs resolus : montagne supprimee en memoire par le filtre d'ouverture (carte non enregistree) -> filtre restreint ; navigation verrouillee apres chargement -> voir Regles_BP ; centre de l'arene hors zone de navigation -> boite elargie
- L_C2_Region (version precedente) validee en jeu par Nico comme suffisante

#### Reprise : tout en souterrain + niveau 25
- Village troglodyte, ascenseur et salle du Jewel (Jewel Eater x3, sans BP), sortie ouest scellee ; montagne recouvrant tout l'interieur ; navigation verifiee jusqu'a la salle du Jewel
- BP_ProgressionComponent : plafond 25 ; DT_HeroLevel : lignes 11-25 ; compile OK, PIE non teste
- Plan des cartes de l'acte 1 : Docs/Architecture/Continent_Sud_Plan.md

#### Mines refaites (retour Nico : raccourcis sans interet, tout au meme niveau)
- 3 etages + salle du Jewel dessous ; porte a mi-parcours et grand monte-charge de 36 m vers le village ; fontaine des Mines retiree
- Navigation verifiee de bout en bout, PIE non teste ; invites du grand monte-charge inversees (acteur en bas)

- Retour Nico : grand monte-charge deplace dans la salle d'entree (plus de 2e entree au village) ; fontaine Fountain_C2_Jewel (RequiredBossID Boss_Jewel) ; navigation verifiee, PIE non teste

- Bug resolu : heros a travers les ascenseurs -- cause 1 : acteur BP_Shortcut_Lift sans tick (fix : Event Tick) ; cause 2 : sol/plafond de la salle d'entree en travers du puits du grand monte-charge (fix : monte-charge hors de la salle) ; invites Monter/Descendre selon le sens reel ; PIE scripte 4 ascenseurs, a valider par Nico

#### Dettes restantes
- Carte de test L_C2c_Greybox sans navigation ; materiaux / habillage

#### Etat final
Tout C2 existe en blocs sur L_C2_Region ; a parcourir en jeu.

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

