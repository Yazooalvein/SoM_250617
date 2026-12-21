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

