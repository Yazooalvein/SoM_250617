# ART-Pipeline — Suivi de mise en place

Doc de travail tenu par Claude Code. Il remplace le doc de session claude.ai à partir du 14/12/2026. Les conventions d'export, le routage des tâches et le flux d'un asset sont dans `Docs/Architecture/ART_Pipeline.md`.

Règles de mise à jour :
- Cocher un test dès qu'il passe, avec la date dans le journal.
- Nouvelle ligne de journal **en haut** du tableau.
- Une décision importante va aussi dans `Docs/Architecture/Decisions.md`.

## Objectif

Claude Code orchestre la production d'assets 3D de SoM avec des outils locaux et gratuits, de l'image de concept à l'asset importé dans UE5.7. Pilote : Lapyn. Coût hors abonnement Claude Pro : 0 €.

## Machine et disques

PC Unreal : Ryzen 7 5800X3D, 32 Go DDR4, RTX 3080 Ti (12 Go de VRAM).

| Disque | Usage dans le pipeline |
| --- | --- |
| C: (187 Go libres au 14/12/2026) | Outils, modèles IA (Ollama, ComfyUI), fichiers de travail du pilote |
| E: | Réservé aux jeux, rien du pipeline |
| D: | Archives et sauvegardes (.blend hors repo, anciennes versions UE) |

Garder au moins 40 Go libres sur C:. Règle GPU : un seul gros occupant de la VRAM à la fois (UE5.7, Ollama, ComfyUI, rig auto).

## Prérequis

- [x] Au moins 25 Go libres sur C: (187 Go)
- [x] Ollama 0.40.22 et Blender 5.3.1 installés
- [x] Claude Code installé (`C:\Users\nmarc\.local\bin\claude.exe`) et connecté au compte Pro
- [x] grill-me (mattpocock-skills) et Blender Skills (blender-agent-skills 2.0.0) installés
- [ ] `C:\Users\nmarc\.local\bin` ajouté au PATH
- [x] Pilote NVIDIA : 616.56 conservé (CUDA 13.4, suffisant pour ComfyUI cu130+) ; 621.47 non installé (écritures SSD non voulues signalées)
- [x] 7-Zip installé
- [ ] Image de concept de Lapyn prête, fond uni de préférence
- [ ] Sauvegarde du projet UE5.7 avant le premier import scripté

## Phases

1. **Phase 1 — Orchestrateur et Blender (environ 2 Go).** Claude Code, Blender 5.3.1, Blender Skills. Tests T01 à T04.
2. **Phase 2 — Génération locale (environ 19 Go).** ComfyUI, TRELLIS.2 + Pixal3D en int8 (TRELLIS v1 en repli), pont Claude Code → ComfyUI. Tests T05 à T08.
3. **Phase 3 — Pilote Lapyn (environ 5 Go de travail).** De l'image de concept au clip test dans UE5.7 ; rig avec SkinTokens si retenu, sinon AccuRIG. Tests T09 à T12.
4. **Phase 4 — Délégation locale (environ 7 Go).** Qwen3.5-9B dans Ollama (`ollama pull qwen3.5:9b`, 6,6 Go), serveur MCP de délégation, règles dans CLAUDE.md. Tests T13 et T14.

## Cahier de tests

| ID | Phase | Test | Résultat attendu | Statut |
| --- | --- | --- | --- | --- |
| T01 | 1 | Claude Code lit CLAUDE.md et résume l'état du projet | Résumé fidèle des jalons C1 et des dettes actives | OK (14/12/2026) |
| T02 | 1 | Connecteur MCP Blender enregistré | `claude mcp list` affiche blender | Optionnel (voir questions) |
| T03 | 1 | Claude crée un cube de 1 m dans Blender et l'exporte en FBX | FBX dans `Art/Source/Test/` | OK (14/12/2026) |
| T04 | 1 | Import du cube dans UE5.7 [Nico] | Cube de 100 cm, posé au sol, sans avertissement | OK (14/12/2026) |
| T05 | 2 | ComfyUI charge le workflow TRELLIS.2 seul | Aucun nœud ni modèle manquant | OK (14/12/2026) |
| T06 | 2 | Génération d'un prop simple depuis une image | .glb sans erreur mémoire ; temps et pic de VRAM notés | OK (14/12/2026) — 76,5 s, pic 11,1 Go |
| T07 | 2 | Claude lance une génération seul via l'API de ComfyUI | .glb récupéré dans `Art/Source/` | OK (14/12/2026) |
| T08 | 2 | Claude vérifie la VRAM libre (`nvidia-smi`) avant de générer | Génération lancée seulement VRAM libre | OK (14/12/2026) |
| T09 | 3 | Génération de Lapyn depuis son concept [Nico] | Silhouette validée par Nico | À faire |
| T10 | 3 | Nettoyage Blender : échelle, origine, décimation, PBR | 10 000 triangles au plus, matériaux PBR assignés | À faire |
| T11 | 3 | Rig (SkinTokens ou AccuRIG) puis vérification dans Blender | Os nommés proprement, aucun os racine parasite ; pic de VRAM noté | À faire |
| T12 | 3 | Export FBX, import scripté dans UE5.7, clip test [Nico] | SK_Lapyn s'anime sans déformation grave | À faire |
| T13 | 4 | Claude délègue un message de commit à Ollama | Message relu par Claude, puis accepté ou corrigé | À faire |
| T14 | 4 | `ollama stop`, puis génération TRELLIS | Génération réussie juste après l'arrêt d'Ollama | À faire |

## Décisions prises

| Date | Décision |
| --- | --- |
| 14/12/2026 | `.glb` générés hors git pendant le pilote (`*.glb` dans `.gitignore`), comme les .blend ; Git LFS tranché après Lapyn |
| 14/12/2026 | Workflows et scripts ComfyUI versionnés dans `Art/Pipeline/ComfyUI/` ; modèles et sorties restent dans `C:\AI\ComfyUI\` |
| 14/12/2026 | Pixal3D écarté (accès bloqué dans l'UE par Tencent, même motif que Hunyuan3D) ; workflow TRELLIS.2 seul, modèle int8 uniquement, DINOv3 `vit_l` pris dans le dépôt TRELLIS.2. À rouvrir seulement si T09 déçoit |
| 14/12/2026 | ComfyUI en version portable (build NVIDIA), dans `C:\AI\ComfyUI\` : pilotable par script, environnement Python figé, pas de mise à jour automatique |
| 14/12/2026 | Pilote NVIDIA gardé en 616.56 ; 621.47 écarté pour le moment (écritures SSD non voulues signalées) |
| 14/12/2026 | Dossiers UE : `/Game/Art/<Catégorie>/<NomAsset>/`, pas de `/Game/SoM/` ; essais dans `/Game/Art/Test/`, .uasset de test hors repo |
| 14/12/2026 | `Art/Source/Test/` = dossier commun des essais du pipeline (exception à `Art/Source/<NomAsset>/`) |
| 14/12/2026 | `UCX_` seulement pour les props dont la forme compte ; sinon collision générée par Unreal |
| 14/12/2026 | Nico travaille désormais avec Claude Code seul ; le chat claude.ai sert aux revues, à l'architecture et à la veille |
| 14/12/2026 | Modèles IA locaux sur C: ; E: reste réservé aux jeux |
| 14/12/2026 | Blender piloté par Blender Skills sans fenêtre ; preset `unreal` + `mesh_smooth_type=FACE` forcé |
| 08/12/2026 | Assets IA = placeholders de prototype ; Hunyuan3D hors pipeline (licence hors UE) |
| 08/12/2026 | TRELLIS.2 int8 en premier essai, TRELLIS v1 en repli si T06 échoue |
| 08/12/2026 | Pilote : Lapyn. Fichiers .blend hors repo pendant le pilote ; Git LFS tranché après |

## Questions ouvertes

- [x] ComfyUI en version portable ou Desktop ? → Portable (décision du 14/12/2026)
- [x] TRELLIS.2 tient-il dans 12 Go en int8 ? → Oui, avec upsample 1024 et texture 2048 : pic de 11,1 Go dont ~3,2 Go pris par le bureau (T06). Marge faible : UE, Ollama et Blender GUI fermés pendant une génération
- [x] Pixal3D : licence MIT, mais la page Hugging Face de TencentARC bloque l'UE (`extra_gated_eu_disallowed`) → écarté (décision du 14/12/2026)
- [x] Les .glb générés (≈ 40 Mo, sans LFS) vont-ils dans git ? → Non pendant le pilote : `*.glb` dans `.gitignore` (décision du 14/12/2026)
- [ ] Retenir SkinTokens pour le rig automatique (successeur d'UniRig, MIT, environ 14 Go de poids) ?
- [ ] T02 encore utile ? Blender Skills suffit pour les exports ; un connecteur MCP ne servirait qu'à travailler dans une session Blender ouverte.
- [ ] Migration du projet (5.7.4) vers UE5.8 (installé le 14/12/2026) ou UE5.9 (sorti le 10/12/2026, Unreal MCP et Unreal Assistant intégrés) : avant ou après le pilote Lapyn ? Compatibilité du plugin UnrealClaude 1.4.5 à vérifier ; sauvegarde du projet sur D: avant toute migration.
- [ ] `Docs/Registry/` : à versionner ou à ajouter au `.gitignore` ?

## Outils en veille (14/12/2026)

| Outil | Verdict | Note |
| --- | --- | --- |
| Blender Skills (EL4CTEO) | Adopté | Installé ; preset unreal à compléter par le lissage par face |
| grill-me (Matt Pocock) | Adopté | Installé ; pour cadrer une phase ou un skill avant de construire |
| Zetta 3D | À tester | Cloud, plan gratuit, CLI pour agents, plugin UE5 en bêta ; comparer à TRELLIS.2 sur Lapyn |
| Caveman | À tester | Gain mesuré indépendamment : 8,5 % de tokens de sortie ; seulement pour les boucles autonomes |
| find-skills (Vercel) | Plus tard | Proposer seulement ; chaque installation validée par Nico (risque d'injection) |
| Sculta | Plus tard | Hard-surface et blockouts du couloir C1, GPL |
| MiniMax H3 | Écarté | Modèle vidéo, poids exclus dans l'UE |

## Journal

| Date | Étape | Résultat |
| --- | --- | --- |
| 14/12/2026 | T08 — fin de phase 2 | OK : `run_prompt.py` vérifie la VRAM libre (`nvidia-smi`) avant de démarrer ComfyUI ; seuil par défaut 9 728 MiB (9,5 Go, pic TRELLIS.2 mesuré 8,2 à 9,2 Go), option `--min-free-vram` ; liste les occupants à fermer (UE, Blender, modèles Ollama chargés). Refus testé : seuil impossible → code 3, serveur non démarré ; Blender sans fenêtre détecté → « Fermer : Blender ». Cas nominal : 10 133 MiB libres ≥ seuil → génération OK, 74,4 s, pic 10,6 Go, serveur arrêté. Phase 2 terminée (T05 à T08). Commit de fin de phase 2 préparé (Journal, CLAUDE.md, Roadmap, index) |
| 14/12/2026 | .glb hors git | `*.glb` ajouté au `.gitignore` (aucun .glb suivi auparavant) ; convention ajoutée à ART_Pipeline.md. Non commité |
| 14/12/2026 | T07 | OK : `run_prompt.py` étendu (--start-server, --prefix, --seed, --image, --copy-to) ; Claude démarre ComfyUI, génère (graine 7), copie le .glb final dans `Art/Source/Test/SoM_T07_axe.glb` (39 Mo) et arrête le serveur. 64,5 s, pic VRAM 11,2 Go (base 2,2 Go). Vérifié dans Blender : 699 794 tris, 3 textures, UV, aucune erreur. .glb non commité |
| 14/12/2026 | Rangement après T06 | `Art/Pipeline/ComfyUI/` créé : workflow UI TRELLIS.2 seul, prompt API 12 Go (SaveGLB, upsample 1024, texture 2048), `make_trellis_only.py`, `ui_to_api.py`, `run_prompt.py`. Convention ajoutée à ART_Pipeline.md et Decisions.md. Archive ComfyUI (2 Go) supprimée de `C:\AI\_downloads\`. Non commité |
| 14/12/2026 | T06 | OK : hache viking du template, sans interface via l'API. Réglages 12 Go : upsample 1536 → 1024, texture 4096 → 2048. 76,5 s, pic VRAM 11,1 Go (base bureau 3,2 Go), aucune erreur mémoire. Sorties dans `C:\AI\ComfyUI\ComfyUI\output\3d\` : structure (4 264 tris), peint, final (699 746 tris, 3 textures, UV, ~1 m). Rendu Blender conforme au concept ; yeux émissifs perdus, runes simplifiées, orientation à recaler. Notes : Save3DAdvanced/Preview3DAdvanced exigent le navigateur → remplacés par SaveGLB ; convertisseur UI → API à gérer COLOR et COMFY_DYNAMICCOMBO_V3 (`sign_mode.fill`) |
| 14/12/2026 | T05 | OK : workflow `SoM_TRELLIS2_image_to_model.json` (dérivé du template officiel, Pixal3D et MoGe retirés, DINOv3 `vit_l`) dans `C:\AI\ComfyUI\ComfyUI\user\default\workflows\`. Vérifié via l'API du serveur : 40 types de nodes tous présents, 5 modèles détectés, aucune erreur au démarrage. Modèles TRELLIS.2 téléchargés (int8, 2 VAE, DINOv3 vit_l, BiRefNet ; 8,5 Go), SHA-256 vérifiés |
| 14/12/2026 | Compatibilité TRELLIS.2 | TRELLIS.2 et Pixal3D natifs dans ComfyUI v0.48.0 (`nodes_trellis2.py`, template `3d_pixal3d_trellis2_image_to_model` présent) : aucun node communautaire ni wheel compilée. Licences : TRELLIS.2 MIT ; DINOv3 licence Meta (mondiale, usage commercial permis, propriété des sorties floue) ; Pixal3D MIT mais bloqué UE sur Hugging Face. Modèles TRELLIS.2 seul ≈ 9 Go, avec Pixal3D ≈ 16 Go. Rien téléchargé, en attente de décision |
| 14/12/2026 | Installation ComfyUI portable | v0.48.0 build NVIDIA installée par Claude Code dans `C:\AI\ComfyUI\` (4,6 Go). Python 3.13.14 embarqué, PyTorch 2.14.1+cu130, RTX 3080 Ti détectée avec le pilote 616.56. Démarrage sans interface sur 127.0.0.1:8188 OK (`/system_stats` répond), puis arrêt. Archive gardée dans `C:\AI\_downloads\` |
| 14/12/2026 | Commit, push et correction des dossiers UE | Commit 9f59d0a pushé (docs phase 1 + Art/Source/Test). Écart T04 levé : `/Game/Art/Test/` est le bon chemin, convention corrigée (pas de `/Game/SoM/`). Cube retiré de NewMap ; SM_TestCube.uasset gardé hors du repo. Correction commitée et pushée (c26517d) |
| 14/12/2026 | T04 — fin de phase 1 | T04 OK : SM_TestCube importé par Interchange, aucun avertissement, 100 × 100 × 100, 12 triangles / 24 vertices, ombrage plat, collision boîte, posé au sol (snap End sans déplacement). Écart : importé dans `/Game/Art/Test/` au lieu de `/Game/SoM/Art/Test/SM_TestCube/`. Phase 1 terminée (T02 optionnel) |
| 14/12/2026 | Conventions et suivi | ART_Pipeline.md complété (dossier Test, règle UCX_, lissage FACE forcé) ; 3 décisions consignées dans Decisions.md ; ART_Pipeline_Session.md ajouté à l'index. T04 lancé par Nico. Non commité |
| 14/12/2026 | Bascule vers Claude Code | Doc de session déplacé dans le repo ; som-commit-protocol adapté aux commits git locaux |
| 14/12/2026 | T01 et T03 | T01 OK. T03 OK : SM_TestCube.fbx exporté par Blender Skills ; pivot corrigé au sol ; lissage par face forcé. ART_Pipeline.md ajouté au repo et à l'index, non commité |
| 14/12/2026 | Claude Code et skills | Claude Code, grill-me et Blender Skills installés ; MCP UnrealClaude du projet accepté |
| 14/12/2026 | Veille outils | Blender Skills et grill-me retenus ; Zetta 3D et Caveman à tester ; MiniMax H3 écarté |
| 14/12/2026 | Ollama | Version 0.40.22 ; modèles sur C: (`C:\Users\nmarc\.ollama\models`) |
| 14/12/2026 | Nettoyage du PC | C: passe de 21 à 187 Go libres |
