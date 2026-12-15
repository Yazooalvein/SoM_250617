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
| Boss (Mantis) | 15 000 à 30 000 | 2048 px |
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
8. Claude exporte en FBX selon les conventions, puis importe dans UE5.7 par un script Python Unreal.
9. **[Nico]** Contrôler l'asset dans UE5.7 (échelle, matériaux, et un clip test pour un personnage).
10. Claude met à jour le Journal et le dashboard Registry, puis commite selon som-commit-protocol.

## Outils

- Blender 5.3.1 piloté par le plugin Claude Code `blender-agent-skills` (preset d'export `unreal`), sans fenêtre Blender.
  - Le preset `unreal` de Blender Skills ne règle pas le lissage : toujours forcer `mesh_smooth_type=FACE` (`--set mesh_smooth_type=FACE`).
- Génération : ComfyUI + TRELLIS.2 int8 (TRELLIS v1 en repli). Hunyuan3D exclu (licence hors UE).
- Rig et animation : scripts Blender du pipeline dans `Art/Pipeline/Blender/` (versionnés) ; canaux sémantiques décrits en tête de `anim_build.py`.
- Modèle local : Ollama + Qwen3.5-9B, modèles sur C:.
