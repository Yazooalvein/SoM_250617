# Mesh Terrain + PCG -- habillage de niveau (methode testee le 21/12/2026)

Statut : valide a l'oeil par Nico sur la carte de test `/Game/Maps/Test/L_Test_MeshTerrain`. Pas encore applique a une vraie map ; pas teste en PIE (collision, navmesh, echelle vs heros).
Pilotable en entier par Claude via le MCP `unreal59` (editeur ouvert). Journal de la session : Docs/Journal_Modifications.md (21/12/2026, MAP-MeshTerrainTest).

## Plugins (experimentaux, UE 5.9, Engine/Plugins/Experimental)
Actives dans `SoM_250617.uproject` : MeshPartition, MeshTerrainMode, PCGBiomeCore, PCGBiomeSample, PCGMeshPartitionInterop (PCG, PCGToolset, Landmass deja actifs).
Risque : experimental, le comportement peut changer a chaque version. Avertissement vu dans l'editeur : « MeshPartition: the transformer pipeline is temporarily disabled » (cause inconnue, sans effet visible).

## Assets et acteurs de la carte de test
| Element | Role |
|---|---|
| `Art/Ground/MPD_SoM` | MeshPartitionDefinition (copie de MPD_Default du plugin, ne jamais modifier l'original) : materiau, canaux Red / Green / Blue / Yellow |
| `Art/Ground/M_Ground_Blend` | Materiau : UV monde (TileSize 400), TexGrass x TintGrass et TexDirt, Lerp dont l'alpha = ChannelSample(Red) |
| `PCG/PCG_SoM_Scatter` | Graphe de dressing (PCG_SoM_Test = premier essai, a supprimer) |
| `MeshPartition_0` | Terrain 60 x 60 m |
| `Relief_Noise` (ModifierActor) | NoiseModifier FBM, intensite 800 cm, 4 octaves, couverture 6000 x 6000 x 2000 |
| `Chemin_Spline` (ModifierActor) | `PathSpline` (5 points calees sur le sol) + SplineModifier (plateau 150, transition 350, weightChannels Red = 1) + `ExclusionSpline` (polygone ferme ±450 cm, tag `PathExclusion` sur l'acteur et le composant) |
| `PCGVolume_Test` | Volume 60 x 60 m (echelle 30, 30, 20) portant le graphe |

## Recette
1. **Terrain** : `unreal.get_editor_subsystem(unreal.MeshPartitionToolsetSubsystem).create_rectangle_mesh_partition(Vector2D(taille), IntPoint(resolution))` ; definition = copie de MPD_Default dans /Game ; materiau dans `MPD.material`.
2. **Relief** : `ModifierActor` + `ActorToolset.add_component(actor, unreal.NoiseModifier, nom)` (le ModifierActor est cree SANS composant) ; `affected_mega_mesh` = le terrain ; la couverture (`UnscaledCoverage`) se regle par ObjectToolset.
3. **Chemin** : SplineComponent (points au sol - 8 cm) + `SplineModifier` (`bp_set_spline_component`, `affected_mega_mesh`) ; `weightChannels` = [{weightChannelName: {name: "Red"}, value: 1, blendMode: AlphaBlend}] pour ecrire dans le canal, `writeMode` 3 par defaut (relief + poids, suppose).
4. **Materiau** : WorldPosition -> mask RG -> / TileSize = UV ; MeshPartitionResource ("Channel Texture") -> MeshPartitionChannelSample (channel = Red, meshPartitionDefinition = MPD) = alpha du Lerp herbe / terre. Un canal = une couche : Green / Blue / Yellow restent libres (pierre, fleurs...).
5. **Scatter PCG** (graphe 2 branches Big / Small) : `Mesh Partition Query` en queryType **Final** (Base ignore le relief) -> `Surface Sampler` -> `Extents Modifier` (z 2000) -> `Difference` avec la surface du couloir -> `To Point` -> `Extents Modifier` (retour) -> `Spatial Noise` (FBM, cible $Density, echelle 1500 / 700) -> `Density Filter` (0,33 / 0,25) -> `Self Pruning` -> `Transform Points` (yaw 0-360, echelle uniforme 0,8-1,3) -> `Static Mesh Spawner` (selecteur pondere, entrees : descriptor.static_mesh + weight).
   Couloir : `Get Spline Data` (AllWorldActors, ByTag PathExclusion) -> `Create Surface From Spline` -> pin Differences.
6. **Generation** : `PCGComponent.cleanup_local(True)` puis `PCGToolset.ExecuteGraphInstance(composant)` ; inspecter avec `GetNodeDataView(composant, noeud, attributeName='$Density')`.

## Gotchas
- **Spatial Noise Perlin2D = constante (0,518)** en 5.9 : utiliser FractionalBrownian2D (ou Caustic2D). L'echelle du transform est la taille du motif en cm (1500), pas une frequence.
- **Difference points - surface** : ne retire que les points dont l'emprise chevauche le plan z de la surface (±extents autour de z = 0). Sur un terrain avec relief, allonger les extents en z (2000) avant la difference, les restaurer apres.
- `Create Surface From Spline` exige une spline **fermee** ; un chemin ouvert se transforme en couloir (polygone gauche + droite inverse, offset calcule en Python).
- L'editeur insere seul des noeuds de conversion (Filter Data - Spline, To Point) : relire `GetGraphStructure` avant de deconnecter.
- Python : `Vector3d` et `HitResult` sont opaques -> `EditorToolset.ObjectToolset.GetProperties / SetProperties` (JSON, champs en camelCase, `ChannelName` = {"name": ...}) ; `HitResult.to_tuple()` : [0] = touche, [5] = impact_point.
- Un parametre de toolset mal nomme est refuse sans effet (les messages donnent les noms valides). Une sauvegarde lance une « slow task » qui bloque les appels MCP jusqu'a sa fin.
- Mesures de controle utiles : hauteur du sol par `SystemLibrary.line_trace_single` (canal Visibility), ecart prop/sol (resultat : -6 a +8 cm), instances dans le polygone du couloir (resultat : 0).

## Limites connues et suite
- Motif d'herbe repetitif (damier), bords du terrain francs, relief (800 cm) a calibrer a l'oeil, taille des arbres vs heros a verifier en PIE.
- Prochain test : appliquer la methode a une COPIE de `L_C2a_VillageExit` (greybox de Nico), puis navmesh et collision en PIE.

## Variante greybox (L_C2a_VillageExit_Habille, 21/12/2026)
Greybox = blocs de sol + murs bas + barrieres invisibles : pas de Mesh Terrain, habillage PCG par-dessus (journal 21/12/2026, MAP-VillageExit-Habillage). Graphe : `/Game/PCG/PCG_SoM_Level`, volume `PCGVolume_Habillage` (echelle 103 x 73 x 6).
- **Etiquettes d'acteur** (a poser par script sur la copie) : `DressFloor` (Greybox/Sols, Salles, Rampes), `DressGrass` (sols en MI_Ground_Herbe), `DressWall` (Greybox/Murs), `KeepClear` (spawns, fontaines, raccourcis, PlayerStart).
- **Points** : `World Ray Hit Query` (actorTagFilter Require + actorTagsList, canal WorldStatic) -> `Surface Sampler`. Les rayons ne touchent que les acteurs etiquetes : hauteur = sol reel, jamais un mur ni une barriere.
- **Exclusion** : `Get Actor Data` (AllWorldActors, ByTag KeepClear, bSelectMultiple, mode GetSinglePoint) -> `Extents Modifier` 400 / 400 / 2000 -> `Difference` (meme astuce Tall / Flat que ci-dessus).
- **Branches** : lisiere arbres (RayWall, offset z -100 absolu, ArbreVivantA / B) ; lisiere roches (RayWall, RocheGrosse / AmasPierres / Souche) ; tas sur l'herbe (RayGrass) : buissons + fougeres, herbes hautes, fleurs, un bruit FBM par type ; filler clairseme sur tous les sols.
- **Reglages mesures** : bruit FBM, seuil du Density Filter 0,40-0,45 pour des tas (0,55-0,62 en donne trop peu : 39 buissons contre 234) ; Surface Sampler : la grille suit les extents des points (extents 250 = un point tous les 5 m).
- **Sols** : couloirs (largeur < 8 m) = terre, salles = herbe ; les blocs de terre sont abaisses de 2 cm (tag DressLowered) car les blocs du greybox se chevauchent dans le meme plan (z-fighting).
- **Arche** : StaticMeshActor `Arche_Raccourci1` (SM_Prop_ArcheRuine, echelle 1,4, yaw de la porte + 90, sans collision) sur BP_Shortcut_Door.
- `GetNodeDataView` relance la generation (inspection activee) : preferer compter les instances ISM en Python.

## Collision, murs invisibles, navmesh et zones de poursuite (21/12/2026)
- **Murs gris** : set_actor_hidden_in_game(True) sur les acteurs DressWall ; collision BlockAll gardee ; les barrieres invisibles du greybox restent.
- **Collision des props PCG** : dans le graphe, SpawnerBig (arbres) et WRock (roches, pierres, souches) : descripteur body_instance.collision_profile_name = BlockAll, use_default_collision = False, can_ever_affect_navigation = True. Petits props (buissons, fougeres, herbes, fleurs) : NoCollision. Pour appliquer : component.cleanup_local(True) puis PCGEditor.PCGEditorSubsystem.ExecuteGraphInstance (une regeneration simple laisse l'ancien profil).
- **Navmesh** : un NavMeshBoundsVolume couvrant la carte (z de -400 a +1000) ; console RebuildNavigation pour construire ; verifier avec NavMeshToolset (GetNavMeshBuildStatus, FindPath entre spawns). Marche max du navmesh = 35 cm : une marche de greybox plus haute coupe le niveau.
- **Zones de poursuite** : NavModifierVolume avec area_class = NavArea_Null aux passages entre zones (le heros ne l'utilise pas, les ennemis ne trouvent plus de chemin). Fonctionne avec MoveToActor sans toucher aux BP ; l'ennemi retourne a HomeLocation (Enemy_AI_Behavior.md). Poser avec EditorActorSubsystem.spawn_actor_from_class ; la coupure doit etre mince le long du couloir (yaw 0 pour un couloir sur Y).
- **L_C2a_VillageExit_Habille** : coupures NavCut_A_B et NavCut_B_C_Rampe ; rampe a 23 degres (sommet a z 398 = dessus de la plateforme).

## Variante "plaine aeree" (22/12/2026, remplace l'habillage PCG de la copie C2a)
- Pas de Mesh Terrain ni de PCG : `Art/Pipeline/auto/ue/mk_plaine.py` (terrain et montagne en GeometryScript sans collision, decor pose par script) puis `mk_chemin.py` (chemin, bordure, barrieres).
- Limites reelles = murs du greybox (`Greybox/Murs`, `BarrieresInvisibles`), PAS le contour des sols : partir d'un remplissage depuis F1, et verifier les trous par balayage physique.
- **GeometryScript** : toujours fournir `uv0`, sinon `create_new_static_mesh_asset_from_mesh` plante l'editeur (assert NumUVs > 0). Triangles (a, c, b) pour une face vers le haut sur une grille X/Y.
