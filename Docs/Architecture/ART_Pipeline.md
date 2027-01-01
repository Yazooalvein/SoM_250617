# ART-Pipeline — Conventions pour Claude Code

Source : doc ART-Pipeline (Claude Docs, claude.ai), extrait le 14/12/2026. Ce fichier est la référence que Claude Code applique dans le repo. Toute modification de convention passe par une décision consignée dans `Docs/Architecture/Decisions.md`.

## Objectif

Claude Code orchestre la production d'assets 3D de SoM avec des outils locaux et gratuits, de l'image de concept jusqu'à l'asset importé dans UE5.7. Pilote : Lapyn. Coût hors abonnement Claude : 0 €.

Rappel : les assets IA sont des placeholders de prototype. Un éventuel produit final passerait par de vrais artistes.

## Conventions d'export Blender → UE5.7

| Sujet | Convention |
| --- | --- |
| Unités | 1 unité Blender = 1 m ; le cube test de 1 m doit arriver à 100 cm dans UE |
| Transforms | Rotation et échelle appliquées avant export ; origine au sol, au centre de l'objet |
| Orientation des personnages | Même convention que le Mannequin UE, à confirmer au premier import de Lapyn |
| Armature | Objet armature nommé explicitement ; vérifier qu'aucun os racine parasite n'apparaît à l'import |
| Format | FBX pour les skeletal meshes ; FBX ou glTF pour les static meshes |
| Lissage | Smoothing exporté par face, pour éviter les avertissements d'import |
| Collisions | Meshes de collision préfixés `UCX_` pour les props dont la forme compte ; sinon, collision générée par Unreal |
| Nommage | `SM_` static mesh · `SK_` skeletal mesh · `T_` texture · `M_` matériau · `A_` animation |
| Dossiers UE | `/Game/Art/<Catégorie>/<NomAsset>/` (pas de dossier `SoM` à la racine du Content) |
| Sources | Images de concept et scripts dans `Art/Source/<NomAsset>/`, versionnés ; les .blend et les .glb générés restent hors du repo pendant le pilote (`*.glb` dans `.gitignore`) |
| Outils du pipeline | Workflows et scripts ComfyUI dans `Art/Pipeline/ComfyUI/`, versionnés (workflow UI, prompt API, scripts de conversion et de lancement) ; les modèles et les sorties restent dans `C:\AI\ComfyUI\` |
| Essais du pipeline | `Art/Source/Test/` est le dossier commun des essais (exception à `Art/Source/<NomAsset>/`) ; côté UE : `/Game/Art/Test/`. Les assets de test restent hors du repo |

## Budgets de départ (à ajuster après Lapyn)

| Catégorie | Triangles | Textures |
| --- | --- | --- |
| Prop | 500 à 3 000 | 1024 px |
| Mob (Lapyn) | 5 000 à 10 000 | 2048 px |
| Boss | 15 000 à 30 000 | 2048 px |
| Héros | 20 000 à 40 000 | 2048 à 4096 px |

## Routage des tâches

### Délégué au modèle local (mcp local-llm, Qwen3.5-9B)
- Messages de commit et premiers jets d'entrées de Journal_Modifications.md
- Résumés de logs (ComfyUI, import UE, Blender)
- Renommages en masse et listes d'assets à classer
- Toute sortie du modèle local est relue par Claude avant d'être écrite dans le repo

### Réservé à Claude
- Tout script Python exécuté dans Blender (une erreur peut casser une scène)
- Décisions d'architecture, Decisions.md, CLAUDE.md
- Validation finale d'un asset avant export vers UE5.7

### Règle GPU (12 Go de VRAM)
- Un seul occupant de la VRAM à la fois (UE5.7, Ollama, ComfyUI/TRELLIS, rig auto)
- Avant une génération TRELLIS : `ollama stop <modèle>`
- Après une génération : libérer ComfyUI avant de relancer le modèle local

### Sécurité Blender
- Sauvegarder le .blend avant chaque passe de script
- Ne jamais écrire hors de `Art/Source/` et du dossier de travail des .blend

## Flux de production d'un asset

Nico intervient à trois points de contrôle, notés **[Nico]**.

1. **[Nico]** Fournir l'image de concept (Leonardo ou croquis) et la catégorie de l'asset.
2. Claude range l'image dans `Art/Source/<NomAsset>/` et choisit le générateur : TRELLIS par défaut, Meshy pour un modèle important.
3. Claude décharge le modèle Ollama, puis lance la génération via ComfyUI.
4. Claude importe le .glb dans Blender et sauvegarde le .blend.
5. Claude nettoie : échelle, origine, transforms appliqués, décimation au budget, matériaux PBR.
6. **[Nico]** Valider le rendu dans Blender (capture fournie par Claude).
7. Pour un personnage : rig, puis animations.
   - Créature simple ou non humanoïde : rig par script (`Art/Source/<NomAsset>/t11_*.py` pour Lapyn), contrôle `rig_check --profile unreal` et planche de poses de test.
   - Humanoïde : AccuRIG, ou SkinTokens si retenu.
   - Animations : clips décrits dans `Art/Source/<NomAsset>/anims_<nom>.json`, construits par `Art/Pipeline/Blender/anim_build.py`, aperçus MP4 et planches par `Art/Pipeline/Blender/anim_preview.py`. **[Nico]** valide sur les vidéos.
8. Claude exporte en FBX selon les conventions, puis importe dans UE5.9 par script via le MCP officiel (projet migré le 15/12/2026). Voir « Import scripté (UE5.9) » plus bas.
9. **[Nico]** Contrôler l'asset dans UE5.7 (échelle, matériaux, et un clip test pour un personnage).
10. Claude met à jour le Journal et le dashboard Registry, puis commite selon som-commit-protocol.

## Outils

- Blender 5.3.1 piloté par le plugin Claude Code `blender-agent-skills` (preset d'export `unreal`), sans fenêtre Blender.
  - Le preset `unreal` de Blender Skills ne règle pas le lissage : toujours forcer `mesh_smooth_type=FACE` (`--set mesh_smooth_type=FACE`).
- Génération : ComfyUI + TRELLIS.2 int8 (TRELLIS v1 en repli). Hunyuan3D exclu (licence hors UE).
- Rig et animation : scripts Blender du pipeline dans `Art/Pipeline/Blender/` (versionnés) ; canaux sémantiques décrits en tête de `anim_build.py`.
- Modèle local : Ollama + Qwen3.5-9B, modèles sur C:.
- Musique (maquettes) : ACE-Step 1.5 turbo dans ComfyUI, script `Art/Pipeline/ComfyUI/ace_step_gen.py` ; UE fermé pendant la génération ; mixage à reprendre avant tout usage final.
- UE5.9 : MCP officiel de l'éditeur (`http://127.0.0.1:8000/mcp`, serveur `unreal59` de Claude Code), Python éditeur compris. Actif seulement quand UE5.9 est ouvert.

## Matériaux

- Un seul matériau maître PBR : `/Game/Art/Materials/M_Master_PBR`, paramètres de texture `BaseColor` (Color), `Normal` (Normal), `ORM` (Masks : R = AO, G = rugosité, B = métal). Coché « Used with Skeletal Mesh ».
- Chaque asset reçoit une instance `MI_<NomAsset>` de ce maître, rangée avec l'asset, branchée sur ses `T_<NomAsset>_BC/N/ORM`.
- Ne jamais garder les matériaux créés par l'import FBX : Interchange les fait dériver de `FBXLegacyPhongSurfaceMaterial`, qui n'utilise que la couleur et la normale (l'ORM est ignoré).
- Exception : un matériau de couleur unie sans texture (ex. `M_Lapyn_Bouche`) peut rester tel quel en attendant un paramètre de couleur dans le maître.

## Personnage humanoïde (hero)

- Chaîne Blender complète : `bash Art/Source/Hero/chaine_hero.sh` (assemblage tête/corps, nettoyage, squelette aux noms UE Mannequin, skin, export). `--outil` régénère le .blend de l'Outil Greffe.
- Placement tête↔corps : `Art/Source/Hero/Outil_Greffe.bat` (panneau « Greffe » dans Blender), « Valider » écrit `greffe_hero.json`, relu par la chaîne.
- Export FBX d'un squelette : passer la scène en centimètres avant export (`t07_05_echelle_cm.py`) et exporter avec `apply_scale_options=FBX_SCALE_NONE`, sinon l'os root arrive à l'échelle 100 dans UE.
- Réimport UE par-dessus l'existant avec `FbxImportUI.skeleton = SK_Hero_Skeleton` (sockets conservés), puis réassigner `MI_Hero`.
- En jeu : le modèle est animé par retarget depuis le Manny invisible du HC (voir Decisions.md, 15/12/2026).

## Import scripté (UE5.9)

Enchaîné par Claude Code dans un seul script `execute_python` via le MCP UE5.9 :
1. `EditorToolset.SkeletalMeshToolset.ImportFile` : FBX → `SK_`, squelette et clips ; `bCreatePhysicsAsset=False` (le Physics Asset automatique est surdimensionné), `bImportTextures=False`.
2. `EditorToolset.TextureToolset.ImportFile` pour chaque `T_<NomAsset>_BC/N/ORM.png`.
3. Réglages : N = Flip Green Channel + `TC_NORMALMAP` + sRGB off ; ORM = sRGB off + `TC_MASKS`.
4. Renommage des clips `SK_<Armature>_A_*` → `A_*` (`AssetTools.rename_assets`).
5. `MI_<NomAsset>` créée sous `M_Master_PBR`, assignée au slot avec `SkeletalMeshToolset.SetMaterial`.
   - Piège (17/12/2026) : supprimer le matériau créé par l'import **après** l'assignation remet le slot sur `WorldGridMaterial`. Supprimer d'abord les matériaux importés, puis assigner la MI avec `SetMaterial` (un `set_editor_property('materials', ...)` en Python ne tient pas).
   - Piège (17/12/2026, ENEMY-Types) : réimporter le FBX d'un SK déjà présent (Interchange) met à jour le mesh et le squelette, mais **n'importe pas les clips** (ni nouveaux ni modifiés). Réimporter le FBX complet (mesh + clips, `FBXIT_SKELETAL_MESH`, squelette existant) dans un dossier `_tmp`, puis pour chaque clip existant `EditorAssetLibrary.consolidate_assets(nouveau, [ancien])` et renommer le nouveau en `A_*` dans le dossier du mob (montages et ABP gardent leurs références) ; réassigner la MI après le réimport du mesh, supprimer le mesh de `_tmp`. **Jamais d'import `FBXIT_ANIMATION` seul** : il perd l'échelle 100 de l'os `root` (compensation d'unités de Blender) et le mob devient invisible (1/100) pendant ces clips. Contrôle : `AnimationLibrary.get_bone_pose_for_time(clip, 'root', 0, False).scale3d` = 100.
6. Sauvegarde, puis capture `EditorAppToolset.CaptureAssetImage` pour le contrôle visuel.

## Generation automatique (20/12/2026)
- Process, specs, juge et garde-fous : `Art/Pipeline/auto/README.md` ; decision : Decisions.md (ART -- generation automatique du bestiaire).
- Export FBX skeletal : `bake_anim_use_all_actions=True` obligatoire (sinon UE n'importe qu'un clip). Controle des clips : `Art/Pipeline/Blender/anim_qa.py`.

## Props, armes statiques et sols (21/12/2026)
- Chaine statique : `Art/Pipeline/auto/prop_chain.sh Nom H tris [res] [minv]` (sortie `C:/AI/Blender/<Nom>/export/`), import UE `auto/ue/import_static.py` (MI sous M_Master_PBR). `H` = hauteur : ne convient pas aux objets plats (dalle).
- Meshes TRELLIS fins (pilier, arbres) : activer **double face** sur la MI (`base_property_overrides.two_sided`), sinon l'envers disparait dans UE.
- Sols : `/Game/Art/Ground/M_Ground_Tile` (UV alignees monde, `TileSize` en cm, `Tint`) ; nouvelles textures : `auto/night/ground_gen.py` (Qwen vue de dessus + raccord des bords) puis `auto/ue/mk_ground.py`.
- Canal d'animation `gonfle` (echelle uniforme d'os) dans `anim_build.py` ; fleches / projectiles = asset separe (jamais cuit dans le mesh du mob).


## Standard de creation d'un personnage PJ / PNJ (30/12/2026, eprouve sur la tenue du Hero)

Modele : `Art/Source/_Standard/fiche_personnage_exemple.jpg`. Remplace, pour les PJ et PNJ, les etapes 1 a 6 du "Flux de production d'un asset" (l'export et l'import ne changent pas). Bestiaire et props non concernes.

Dossiers : `Art/Source/<Nom>/fiche/` (planche, corps, tete) et `Art/Source/<Nom>/<piece>/` (une par vetement ou accessoire). **[Nico]** valide a chaque porte avant de passer a la suite.

| # | Etape | Outil | Porte |
|---|---|---|---|
| 1 | Dessin initial (qui est le personnage) | fourni par Nico | -- |
| 2 | Planche complete : face, profil, dos en T-pose, fond neutre | Qwen-Image-Edit 2511 | **[Nico]** : design et proportions |
| 3 | Liste des pieces par couche : ce qui passe sur quoi (corps, chemise, veste, epaulieres, ceinture), rigide ou souple | texte | **[Nico]** |
| 4 | Corps nu en argile, plusieurs vues ; tete (buste) a part | Qwen 2511 + LoRA multiple-angles, Pixal3D | **[Nico]** : memes volumes sur toutes les vues |
| 5 | Greffe de la tete, squelette et poids sur le corps nu, poses de test, AVANT d'habiller | `Blender/fiche_rig.sh` | controle des poses |
| 6 | Une image par vetement ou accessoire | Qwen 2511 | **[Nico]** : image par image |
| 7 | 3D de chaque piece | TRELLIS.2 | controle piece seule |
| 8 | Assemblage : mise a l'echelle et ajustement sur le corps, couche par couche, poids copies du corps | `Blender/fiche_tenue_habille.py` (propre au Hero) | -- |
| 9 | Proportions jugees en gris (tete, carrure, epaulieres), avant de soigner les textures | planche Blender | **[Nico]** |
| 10 | Textures et matieres : harmoniser les pieces generees separement | scripts Blender | **[Nico]** |
| 11 | Poses de test habille : ce qui traverse | planche Blender | controle |
| 12 | Allegement et texture unique, puis controle visuel (des defauts apparaissent ici) | `Blender/fiche_final.py` | controle |
| 13 | Import dans un dossier a part, retargeting, puis remplacement et test PIE | `auto/ue/` | **[Nico]** en jeu |

Deux lecons de la tenue du Hero (30/12/2026) :
- **Plusieurs vues par piece.** Chemise, veste et epauliere sont parties d'une seule image de face : la 3D a invente le dos. Donner au moins une image de face et une de dos, surtout pour la veste.
- **Generer les pieces pour ce corps.** Dessiner chaque piece sur la silhouette du corps du personnage (memes proportions, memes bras). Sans cela l'ajustement coute le plus de temps (manches 6 cm trop bas, chemise qui traverse).

Regles :
- Chaque tour repart d'une seule image de reference, jamais d'une vue deja generee (evite la derive).
- Controle des volumes : rendre le modele en gris aux memes azimuts, planche cote a cote avec la fiche, corriger jusqu'a concordance (3 passes maximum, puis decision de Nico).
- Ne pas ecraser l'une sur l'autre les faces interieure et exterieure d'un tissu en le degageant du corps : la cuisson de la texture donne des marbrures.
- Ne jamais ecraser les textures ou le materiau utilises par le heros en jeu : nouvelle version = nouveaux noms.
- A l'import, assigner le materiau avec `SkeletalMeshToolset.SetMaterial` puis relire le slot.
- La texture generee par TRELLIS peut sortir inutilisable (chemise : taches) : controler la piece seule, repeindre au besoin.
- Planche "wireframe" de l'exemple : non retenue. Une image de maillage dessinee n'est pas une topologie exploitable ; les boucles aux articulations se controlent sur le maillage reel (poses de test).
- Formes du visage (blend shapes) : hors standard tant qu'aucun dialogue anime n'est prevu.

### Chaine courte "PNJ habille" (31/12/2026, Pretresse / Forgeron / Artificier) -- REFUSEE en gros plan

Ecart au standard : corps habille d'un seul tenant (pas de corps nu ni de vetements a part). Scripts : `Art/Pipeline/pnj_v2/` (chemins de travail `C:/AI/Blender/Nuit_3112/` a adapter).

1. Face en T-pose (`Qwen-Image-Edit` si besoin) -> `gen.sh` : profils et dos (LoRA angles), detourage, Pixal3D multivue (forme + couleur), environ 6 min. Lancer par `avec_comfy.sh` au premier plan.
2. `cuire.py` : 60-70k tris, texture 2048 cuite depuis la peinture d'origine ; visage redessine en HD et reprojete (`visage.sh`, `visage.json`, `zone.json`) ; `torse.json` pour un motif perdu ; `cape.json` pour ecarter une cape du torse.
3. `rig.py <rig.json>` : squelette du Hero adapte par reperes, poids par zones (cheveux longs, jupe, bottes, cape), poses de test, FBX en cm.
4. Import dans `/Game/Art/Characters/<Nom>_V2/`, IK et RTG dupliques de `Hero_Tenue`.

**Piege** : les sorties "left side view" / "right side view" du LoRA angles sont INVERSEES par rapport aux entrees left / right de Pixal3D. Inversees, devant et dos se melangent et la couleur se delave.

### Erreurs a ne pas refaire (retour Nico du 31/12/2026 : "pas fou")

| Vu dans Unreal | Cause | La prochaine fois |
|---|---|---|
| Qualite annoncee bien au-dessus du reel | Jugement sur de petits rendus sans eclairage | Avant d'annoncer un resultat : captures dans UE, eclairees, en gros plan (visage, mains, pieds) et pendant la course |
| Visages sales, regard barre (Artificier) | Corps entier en une seule generation : quelques dizaines de pixels pour le visage | Tete generee a part puis greffee (etapes 4 et 5 du standard), sans les sauter |
| Meme cause, aggravee | Dessin du visage projete sur un relief qui ne correspond pas | Pas de projection d'un dessin 2D sur un visage 3D |
| Bottes en morceaux (Pretresse), bords dechiquetes (Forgeron) | Maillage d'un seul bloc decoupe par script (`split_edges`) pour supprimer une traine : coques ouvertes | Bottes, jupe et cape = pieces separees et fermees ; ne pas decouper un maillage fusionne pour corriger des poids |
| Jupe et cape raides ou traversees | Poids calcules par zones sur les os des jambes | Prevoir des os propres (ou de la physique) avant de rigger une robe ou une cape |
| Essais perdus (couleur delavee, devant / dos melanges) | Profils gauche / droite inverses | Controler la planche des 4 vues (sens des profils) avant la 3D |

Deroulement : faire UN pilote, le montrer, puis seulement enchainer les autres. Generations au premier plan (`avec_comfy.sh`) : les taches de fond sont arretees quand la RAM manque.

Outils et constats (29/12/2026, pilotes Pretresse et Hero, sorties dans `Art/Source/<Nom>/fiche/`) :
- Etapes 2 et argile de reference : `SoM_QwenEdit2511_GGUF_api.json` (consigne en `9.prompt`). Tour a 8 azimuts : `bash Art/Pipeline/ComfyUI/fiche_tour.sh <reference.png> <prefixe>` (environ 50 s par vue).
- Le LoRA multiple-angles mouchete le fond : le detourer (birefnet) avant la 3D.
- Le dos est invente a partir de la vue 3/4 (Hero : sangles croisees du dos perdues). Si un concept de dos existe, il fait foi a l'etape 5.
- Controler les proportions (bras) a l'etape 2 ; couronne et accessoires fins = objets 3D a part.
- Buste (etape 4) : recadrer serre sur la tete ; consigne "recolorer en argile, style anime conserve" en nommant les accessoires (bandeau, cicatrice), sinon visage realiste et details perdus. Tour avec `fiche_tour.sh ... "close-up"`.
- Essai 3D (29/12/2026, tete du Hero) : Pixal3D 4 vues (`SoM_Pixal3D_multivue_api.json`, entrees `ComfyUI/input/px_front|left|back|right.png`, 6 min, pic 11,2 Go) nettement plus fidele a la fiche que TRELLIS.2 1 vue (dos, profils, meches). Vues du tour a choisir a l'oeil : face 000, gauche 090, dos 180, droite 225 (les azimuts du LoRA sont approximatifs). Couleur / texture non testee (vues argile). Planche : `Art/Source/Hero/fiche/essai3d_tete_planche.png`.
- Chaine complete testee (29/12, Hero) : corps et tete generes avec `SoM_Pixal3D_couleur_api.json` (forme depuis les vues argile, peinture depuis les memes vues recolorees), maillage 1024 / project_back 0.9 / lissage 3, puis `Blender/fiche_greffe.py` (ressoudure, greffe au cou, 40k tris, atlas 2048). Lancer les generations une par une et applications fermees (tache arretee une fois par manque de RAM). Pas encore rigge ni importe dans UE.

## Animations Kimodo -> heros (30/12/2026)

- Chaine : `kimodo_convert --bvh_standard_tpose` (npz -> BVH) -> `Blender/cine_bvh_fbx.py` -> `auto/ue/cine_anims.py` (import sur SK_KimodoSoma, retarget Manny puis heros) ; poses a la main : `Blender/cine_poses.py` ; dash aerien : `auto/ue/cine_dash_aerien.py`.
- Sans la T-pose standard (export Kimodo par defaut), les axes d'os different de SK_KimodoSoma : le mouvement a l'air juste sur la source mais le buste est retourne apres retargeting.
- Sur les poses couchees, Kimodo fait tourner Spine2 jusqu'a 180 deg (Chest compense) : taille essoree. `cine_bvh_fbx.py` repartit la rotation entre bassin et poitrine.
- Controle : rotation entre vertebres voisines (ecart a la reference) sur toutes les images, pas seulement a l'image.
- `cine_anims.py` reecrit les pistes des sequences existantes : montages et LS_ChuteF2 gardent leurs references.

## Animations de creatures Mesh2Motion -> mob existant (01/01/2027)
- GLB : depot Mesh2Motion/mesh2motion-app, `static/assets/<animal>/animations/` (CC0)
- Report par directions de segments, recalage au sol : `Art/Source/Loup/essai_mesh2motion/retarget.py` (table d'os a adapter par creature) ; reference du cou et de la tete = renard debout, pas sa pose de repos
- Export un clip par FBX (`vers_export.py`, `un_clip.py`) ; import UE anim seule sur l'asset existant, `import_uniform_scale=100`
- Verifier la vitesse des pattes au sol contre la vitesse du mob (PlayRate dans l'ABP)

