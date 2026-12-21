# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

### 21/12/2026 -- MAP-VillageExit-Test : collisions des props, murs invisibles, navmesh et coupures par zone sur L_C2a_VillageExit_Habille -- VALIDE EN JEU (Nico, 22/12/2026) ; chemins navmesh verifies par script

#### Carte /Game/Maps/Test/L_C2a_VillageExit_Habille (copie ; l'original est intact) -- OK
- Murs gris du greybox (379, tag DressWall) : caches en jeu (set_actor_hidden_in_game), collision BlockAll gardee ; visibles dans l'editeur. Les 379 barrieres invisibles restent. Le tag DressWall est conserve car le PCG s'en sert pour poser la lisiere.
- NavMeshBoundsVolume NavBounds_Map (dossier Navigation) sur toute la carte (environ 198 x 137 m) ; RecastNavMesh-Default, agent par defaut. Chemins verifies avec NavMeshToolset.FindPath : spawns du sol tous relies.
- Rampe Rampe_est_5 : pente 17,4 -> 23 degres, longueur 1334 -> 1024, pied inchange, sommet a (1818, 10669, 398) = dessus de la plateforme ronde. Avant : marche de 93 cm entre la rampe et la plateforme, donc niveau haut hors navmesh (Lapyn_11, mini-boss, Sporgnon 15 / 16).
- Coupures de poursuite par zone : 2 NavModifierVolume en zone NavArea_Null (dossier Navigation) : NavCut_A_B (couloir y = 7000, zone A = Lapyn 00 a 03, zone B = Lapyn 04 / 05 + Sporgnon 06 a 09) et NavCut_B_C_Rampe (milieu de la rampe, zone C = niveau haut). Le heros passe (pas de collision) ; un ennemi ne peut plus calculer de chemin vers une cible de l'autre zone. Verifie : A3 -> B4 et B9 -> C en echec, A -> A3 et B4 -> B9 en succes.
- Spawn de Lapyn deplace par Nico (Spawn_Lapyn_00 en -7050 / 1250) : un seul mob au depart, deux ensuite.

#### PCG /Game/PCG/PCG_SoM_Level -- OK
- Collision BlockAll (body_instance.collision_profile_name + use_default_collision = False + can_ever_affect_navigation) sur SpawnerBig (ArbreVivantA / B : 93) et WRock (RocheGrosse, AmasPierres, Souche : 198) ; buissons, fougeres, herbes, fleurs restent NoCollision (franchissables).
- Il faut cleanup_local(True) puis ExecuteGraphInstance pour que le changement de descripteur soit applique aux instances (une simple regeneration les laisse en NoCollision).

#### Pieges (detail dans MeshTerrain_PCG.md)
- Un NavMeshBoundsVolume neuf ne construit rien tant qu'on n'a pas lance la console RebuildNavigation (0 tuile active sinon).
- spawn_actor_from_class d'EditorLevelLibrary renvoie None pour NavModifierVolume : utiliser EditorActorSubsystem.spawn_actor_from_class.
- Brosse du NavModifierVolume = 200 cm a l'echelle 1 ; l'axe X local suit le yaw : un yaw de 94 sur un couloir qui suit Y rend la coupure parallele au couloir (inefficace), il faut yaw 0 et la fine epaisseur sur Y.
- FindPath renvoie Error pour un point hors navmesh (spawns des Dardelle a z 750) et Fail / partiel pour une ile non reliee.

#### Dettes restantes
- PIE non teste : comportement reel des groupes (poursuite, retour a HomeLocation a la frontiere de zone), collisions des arbres a hauteur du heros -> MAP-
- Zone C : atteinte par la rampe (coupee) et l'echelle ; a ajuster si les mobs du haut doivent pouvoir redescendre -> MAP-
- Rayon d'agent du navmesh = defaut, a comparer a la capsule des ennemis (Lapyn, Sporgnon) -> ENEMY-
- Copie a reporter dans l'original (volumes de navigation inclus) -> MAP-

#### Validation 22/12/2026
- Nico a valide la map en jeu (test PIE) ; la dette PIE est soldee.

#### Etat final
La copie habillee est jouable pour un vrai test : props solides, murs gris invisibles, navmesh construit et 3 zones de poursuite.

### 21/12/2026 -- MAP-VillageExit-Habillage : methode appliquee a une copie du greybox C2a (carte de test) -- VALIDE A L'OEIL (Nico, "pas mal pour du test") ; PIE NON TESTE

#### Carte /Game/Maps/Test/L_C2a_VillageExit_Habille (copie de L_C2a_VillageExit, l'original est intact) -- OK
- Le greybox n'est pas un terrain (98 blocs de sol, 379 murs de 1 m, 379 barrieres invisibles) : PAS de Mesh Terrain, habillage par-dessus sans deplacer la geometrie validee. Reste hors de l'habillage : vide noir derriere les murs, transitions herbe / terre nettes.
- Etiquettes d'acteur (copie seulement) : DressFloor (sols, salles, rampe), DressGrass (sols d'herbe), DressWall (murs de 1 m), KeepClear (19 spawns, 2 fontaines, porte, echelle, PlayerStart).
- Materiaux : sols de moins de 8 m de large (couloirs) = MI_Ground_TerreChemin (60), salles et rampe = MI_Ground_Herbe (38).
- Bug resolu : le sol de terre clignotait au depart (z-fighting) -> cause : 224 paires de blocs de sol coplanaires et superposes, de materiaux differents -> fix : les 60 blocs de terre abaisses de 2 cm (tag DressLowered), l'herbe passe au-dessus dans les salles.
- Arche : Arche_Raccourci1 (SM_Prop_ArcheRuine, echelle 1,4, yaw de la porte + 90, sans collision) encadre BP_Shortcut_Door (porte 3 x 3 m) ; ouverture ajustee a l'oeil sur capture.

#### PCG /Game/PCG/PCG_SoM_Level (volume PCGVolume_Habillage, echelle 103 x 73 x 6) -- OK
- Source des points : World Ray Hit Query avec filtre de tag (Require) : les rayons ne touchent que les blocs etiquetes, donc hauteur = sol reel (niveaux 0 et 4 m), jamais un mur ni une barriere.
- Lisiere : arbres (ArbreVivantA / B) et rochers (RocheGrosse, AmasPierres, Souche) sur le sommet des murs (DressWall), abaisses de 100 cm = au niveau du sol, cachent le mur ; 93 arbres, 198 pierres / souches.
- Tas sur l'herbe seulement (DressGrass), un bruit FBM par type : buissons + fougeres (315), herbes hautes (1 209), fleurs (447) ; filler clairseme sur tous les sols. Total 2 262 instances.
- Exclusion : Get Actor Data (tag KeepClear, GetSinglePoint) -> Extents Modifier 400 / 400 / 2000 -> Difference ; distance mini mesuree a un point KeepClear : 363 cm.
- Hauteur mesuree : les 345 petits props du premier essai etaient exactement au niveau du sol ; les gros, enfonces de 1 m dans la ligne des murs (voulu).

#### Pieges (detail dans MeshTerrain_PCG.md et Regles_BP.md)
- unreal.Rotator(a, b, c) = (roll, pitch, yaw) : Rotator(0, yaw, 0) couche l'objet ; affecter .roll / .pitch / .yaw par champs.
- Les barrieres invisibles se voient dans l'editeur : set_is_temporarily_hidden_in_editor pour les captures (non sauvegarde).
- Surface Sampler : la grille suit les extents des points (extents 250 = un point tous les 5 m) ; un seuil de bruit eleve donne peu de tas (0,62 -> 39 buissons, 0,45 -> 234).
- Lire GetNodeDataView relance la generation du graphe (inspection activee).

#### Dettes restantes
- Taille des arbres de lisiere a verifier a hauteur du heros (PIE) ; vide derriere les murs, jonctions herbe / terre, vue F1 -> F2 masquee par la lisiere ? -> MAP- habillage
- Copie de la carte : a reporter dans l'original une fois l'habillage valide ; marquages et abaissement de 2 cm a rejouer -> MAP-
- Navmesh et collision des props non testes (PIE) -> MAP-

#### Etat final
Copie habillee du greybox C2a (sols herbe / terre, lisiere d'arbres et de pierres, tas de buissons, d'herbes et de fleurs, arche du raccourci 1) ; aucun BP touche ; l'original intact.

### 21/12/2026 -- MAP-MeshTerrainTest : Mesh Terrain + dressing PCG + chemin en terre (carte de test) -- VALIDE A L'OEIL (Nico, editeur) ; PIE NON TESTE

#### Plugins experimentaux -- OK
- SoM_250617.uproject : MeshPartition, MeshTerrainMode, PCGBiomeCore, PCGBiomeSample, PCGMeshPartitionInterop (Engine/Plugins/Experimental, 5.9) ; PCG, PCGToolset, Landmass deja actifs. Un asset sauve avec eux reste illisible en 5.7 (deja vrai depuis la migration 5.9).
- Avertissement editeur « MeshPartition: the transformer pipeline is temporarily disabled » : cause non trouvee dans le log, sans effet visible.

#### Carte /Game/Maps/Test/L_Test_MeshTerrain -- OK
- Terrain MeshPartition 60 x 60 m (MPD_SoM, copie de MPD_Default) + relief NoiseModifier FBM (800 cm) + chemin SplineModifier (71 m, creuse et ecrit le canal Red).
- Materiau /Game/Art/Ground/M_Ground_Blend : herbe / terre melangees par le canal Red (ChannelSample) ; UV monde comme M_Ground_Tile.
- PCG /Game/PCG/PCG_SoM_Scatter : 2 branches (gros : arbres, souche, roche, amas ; petits : buisson, fougere, fleurs, herbe haute), bosquets par bruit FBM, anti-chevauchement, rotation / echelle aleatoires, couloir d'exclusion autour du chemin. Resultat : 187 instances, 0 dans le couloir, ecart prop / sol de -6 a +8 cm. PCG_SoM_Test = premier essai, a supprimer.
- Recette complete, acteurs et gotchas : Docs/Architecture/MeshTerrain_PCG.md.

#### Bugs resolus / pieges (detail dans MeshTerrain_PCG.md)
- Props dans le chemin malgre l'exclusion (32 sur 219) : la Difference PCG ne retirait que les points a +-50 cm de z = 0 (plan de la surface) -> extents z allonges avant la difference, restaures apres.
- Dressing sans clairieres : Spatial Noise Perlin2D renvoyait une constante (0,518) -> FractionalBrownian2D.

#### Dettes restantes
- Herbe repetitive (damier), bords francs, relief et taille des arbres a calibrer (PIE avec le heros) -> ART- sols / MAP-
- Methode non appliquee a une vraie map (L_C2a_VillageExit, en copie) ; navmesh et collision non testes -> MAP-

#### Etat final
Carte de test avec terrain sculpte, chemin en terre et props poses par PCG hors du chemin ; methode documentee ; aucun BP ni systeme de gameplay touche.
