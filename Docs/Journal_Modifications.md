# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 21/12/2026 -- ART-Nuit : props C2, armes, 3 mobs + boss, sols (generation locale, import UE, 2 cartes de test) -- A VALIDER EN JEU PAR NICO

#### Generation de nuit (ComfyUI Qwen-Image-Edit + TRELLIS.2 + juge Ollama) -- OK
- 41 specs (`Art/Pipeline/auto/night/make_specs.py`, runner reprenable `run_night.sh`) : 32 props C2, 6 armes (epee bronze 1M, epee 2M, fouet, arc, javelot abime, hache 2M), mobs Chobin Hood et Lullabud, boss Jewel Eater. 40/41 jugees OK (Dalle gravee "a regarder"). Refs mobs = les 3 captures du 21/12.
- Garde-fous : `auto_gen.py` juge les objets (`kind` != creature : plus de comptage de pattes) ; le script a ete tue une fois par manque de memoire Windows -> relance (reprise par done.flag).

#### Chaine statique props / armes -- OK
- `prop_chain.sh Nom H tris [res] [minv]` : glb -> nettoyage high/low -> UV -> bake 1024 -> materiau -> `SM_<Nom>.fbx` + T_BC/N/ORM ; `batch_static.py` : 37/37 OK ; import UE `ue/import_static.py` (props -> /Game/Art/Props, armes -> /Game/Art/Weapons, MI sous M_Master_PBR).
- Fleche projectile separee : `SM_Arme_Fleche` (22 polys, 0,56 m, `Source/Arme_Fleche/`).

#### Mobs : nettoyage + rig + animations + import UE -- OK (BP / ABP non faits)
- Chobin Hood (1 m, 9000 tris, 7 clips dont Attack_Shoot, evenement `fleche_tir` f25) ; Lullabud (0,9 m, 4 clips, `morsure_impact` f25, `impact_sol`) ; Jewel Eater (1,6 m, 14000 tris, 6 clips, `griffe_impact` f27 ; Walk/Run non juges visuellement).
- Nouveau canal `gonfle` (echelle uniforme d'os) dans `Art/Pipeline/Blender/anim_build.py` : la tete du Lullabud grossit a l'attaque.
- Chobin Hood : la fleche etait cuite dans le mesh -> `t02b_retirer_fleche.py` (ajustement RANSAC de la hampe, suppression dans high ET low) puis projectile separe.
- Assets : `/Game/Art/Mobs/{ChobinHood,Lullabud,JewelEater}/`.

#### Cartes de test -- A VALIDER EN JEU
- `L_Test_Bestiaire` : zones 7 (Chobin Hood), 8 (Lullabud), 9 (Jewel Eater) ajoutees sans rien detruire (`ue/mk_level_add.py`).
- `L_Test_Props_C2` (/Game/Maps/Test/) : 32 props en 4 rangees avec etiquettes, collision complexe, PlayerStart (-700,-300,100) (`ue/mk_level_props.py`) ; sol herbe, chemin de terre, place pavee, zone d'herbe fleurie.

#### Sols C2 -- OK (rendu vu en editeur)
- 4 textures seamless (Qwen vue de dessus + raccord des bords par fondu 2 passes, `night/ground_gen.py`) : Herbe, HerbeFleurie, TerreChemin, Pierre ; `/Game/Art/Ground/` : `M_Ground_Tile` (UV alignees sur le monde, parametres TileSize / Tint / Roughness) + `MI_Ground_*` (`ue/mk_ground.py`).
- Landscape a couches et chemins en spline : non faits (decision Nico : pas pour l'instant).

#### Bugs resolus
- Pilier brise et Arbre vivant B "casses" : mesh TRELLIS a faces fines / retournees, Blender les affiche des 2 cotes, UE cachait l'envers -> materiau en double face (`two_sided` sur la MI).
- Arbre vivant A (feuillage en eclats sombres, non reparable par normales radiales ni double face) : regenere avec un prompt "houppier rond lisse" (ancienne version dans `Art/Source/Prop_ArbreVivantA_old/`) ; `canopy_normals.py` reste comme outil.
- execute_python : `exec(src)` donne un SyntaxError -> lire en utf-8-sig, remplacer CRLF par LF et passer par `exec(compile(src, nom, "exec"), g)`.

#### Dettes restantes
- Defauts connus : Dalle gravee 2,2 m (H applique a un objet plat), RocheMousse / RocheMoyenne trop grosses et plates, BuissonB 13k tris, museau en bec du Jewel Eater, flammes Brasero / TorchePied = carte noire (-> effet Niagara), ArbreVivantB pale ; sol herbe vif et un peu repetitif, bords nets sans transition.
- Mobs sans BP / ABP / AnimNotify (fleche_tir, morsure_impact, griffe_impact, impact_sol) -> ENEMY-Mountain, ENEMY-Boss2 ; fouet et arc (jalon dedie) a decider.

#### Etat final
Props, armes (importees, non placees), 3 mobs animes et 4 sols sont dans le projet et visibles sur deux cartes de test ; rien n'est branche cote gameplay.
