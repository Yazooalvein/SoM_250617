# Journal des Modifications -- Shadow of Mana

## Objectif
Suivi precis de toutes les evolutions majeures du projet.
On garde ici les 3 dernieres entrees ; les plus anciennes vont dans Docs/Archives/ (lecture de debut de session plus legere).

## Entrees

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

### 21/12/2026 -- SYS-EssenceDrop (Essence lachee a la mort persistee) + correctif respawn a la fontaine -- PIE AUTO OK, VALIDE EN JEU (Nico, 21/12/2026)

#### Persistance du drop d'Essence -- VALIDE EN JEU
- BP_WorldStateComponent : PendingEssenceAmount (int64), PendingEssenceMap (Name), PendingEssenceLocation (Vector) ; SetEssenceDrop(Amount, MapName, DropLocation) = seul point d'ecriture (remplace TOUJOURS le drop precedent, meme a 0) ; ClearEssenceDrop ; SaveData / LoadData vers BP_SaveGame_SoM.DroppedEssenceAmount / DroppedEssenceMap (champ Name CREE) / DroppedEssenceLocation (champs Amount et Location existaient, jamais ecrits).
- BP_SoM_GameMode : GetEssenceDropSpot(HeroLocation) -> DropSpot (line trace vers le bas sur 50 m, canal Visibility ; pas de sol -> LastFountainTransform) ; RespawnPendingEssenceDrop (detruit les BP_EssenceDrop existants puis recree celui de la carte courante si montant > 0) appelee par OnHeroDied et en fin d'ApplyLoadedSave (Continue).
- BP_SoM_PlayerController.OnHeroDied : plus de SpawnActor direct ; SetEssenceDrop(Essence, GetCurrentLevelName, spot + 100 en Z), Essence a 0, RespawnPendingEssenceDrop ; l'AutoSave de RespawnAtLastFountain persiste le tout.
- BP_EssenceDrop : a la recuperation, WorldState.ClearEssenceDrop + GameMode.AutoSave + destruction ; 3 PrintString de debug retires.
- Mort dans l'arene d'un boss : le drop reste a l'endroit de la mort (decision Nico : comme Dark Souls, pas de repli a l'entree ; l'arene n'a ni porte ni verrou).

#### Bug trouve par Nico et corrige : heros bloque apres le respawn a la fontaine
- Symptome : a la 2e mort le heros reapparait et ne bouge plus. Cause : RespawnAtLastFountain et ApplyLoadedSave posaient le heros a l'ORIGINE de l'acteur fontaine, au niveau du sol (z = 0 sur L_C2a_VillageExit) -> capsule a moitie enfoncee. Code d'avant le jalon, revele par la nouvelle carte. Sans save (respawn au PlayerStart, z = 92) le bug n'apparait pas.
- Fix : position de la fontaine + demi-hauteur de la capsule + 5 (valable quel que soit le z de la fontaine : F2 est a z = 400).

#### Tests PIE auto (L_C2a_VillageExit)
- Mort via OnHeroDied : drop de 750 a l'endroit de la mort, Essence heros 0, WorldState rempli (carte L_C2a_VillageExit). 2e mort ailleurs (40) : UN seul drop, de 40, au nouvel endroit. SaveData -> LoadData sur un SaveGame en memoire : drop recree au meme endroit. Recuperation : Essence 40, WorldState vide, aucun drop.
- Mort par le vrai chemin (BPI_TakeDamage.ReceiveDamage) avec fontaine activee : avant le fix heros a z = 0 et immobile (IA_Move sans effet) ; apres le fix z = 92, il avance apres chaque mort.
- Pieges de test : ActivateFountain et les AutoSave ecrasent Saved/SaveGames/Slot_1.sav -> copie avant, restauration apres (sha256 identique) ; un ApplyInput lance pendant un execute_python long fausse la mesure.

#### Dettes restantes
- Changement de carte : CurrentSaveGame vit dans le GameMode (perdu au changement de niveau) -> SYS-FountainTravel doit recharger la save a l'entree de carte puis appeler RespawnPendingEssenceDrop.
- Une mort avec 0 Essence remplace quand meme le drop (comme Dark Souls) ; mort dans le vide (repli sur la fontaine) non testee en jeu.

#### Etat final
SYS-EssenceDrop complet : l'Essence lachee survit a la mort suivante (remplacee), a la sortie du jeu et au Continue ; le respawn a la fontaine ne bloque plus le heros.
