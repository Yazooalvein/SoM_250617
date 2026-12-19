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
- [x] Image de concept de Lapyn prête, fond uni de préférence (`Art/Source/Lapyn/Lapyn_concept_v02.jpg`)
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
| T09 | 3 | Génération de Lapyn depuis son concept [Nico] | Silhouette validée par Nico | OK (15/12/2026) |
| T10 | 3 | Nettoyage Blender : échelle, origine, décimation, PBR | 10 000 triangles au plus, matériaux PBR assignés | OK (15/12/2026) — 8 444 tris, 1,05 m, QA game OK |
| T11 | 3 | Rig (par script pour Lapyn) + mâchoire + 5 clips, vérification dans Blender | Os nommés proprement, aucun os racine parasite ; clips validés sur vidéo par Nico | OK (15/12/2026) — 11 os, rig_check PASS, 5 clips validés |
| T12 | 3 | Export FBX, import scripté dans UE5.7, clip test [Nico] | SK_Lapyn s'anime sans déformation grave | OK 15/12/2026 — import manuel (pas de plugin Python), 5 clips joués, posé au sol en niveau |
| T13 | 4 | Claude délègue un message de commit à Ollama | Message relu par Claude, puis accepté ou corrigé | À faire |
| T14 | 4 | `ollama stop`, puis génération TRELLIS | Génération réussie juste après l'arrêt d'Ollama | À faire |

## Décisions prises

| Date | Décision |
| --- | --- |
| 16/12/2026 | Cartes 2D : Qwen-Image-Edit 2511 (repeinture complète ou partielle) et NoobAI-XL img2img écartés (géographie inventée ou rendu plat) ; rendu de la mappemonde fait par ChatGPT depuis un plan vectoriel. Qwen-Image-Edit garde pour effacer du texte |
| 15/12/2026 | Lapyn mesure 1,05 m de haut, oreilles comprises (×1,75 du premier essai) : le héros (1,80 m) doit pouvoir le frapper sans viser le sol |
| 15/12/2026 | Nettoyage d'un mesh TRELLIS.2 : réparer la topologie sur le high soudé, décimer une copie, redéplier ses UV (sur une copie lissée), puis rebaker high → low (BC, N, ORM). Décimer le mesh texturé directement casse l'atlas UV (28 % de recouvrement mesuré) |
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
- [ ] Retenir SkinTokens pour le rig automatique (successeur d'UniRig, MIT, environ 14 Go de poids) ? → Pas pour Lapyn (rig simple par script, 15/12/2026) ; à rouvrir pour un humanoïde ou un boss complexe
- [ ] T02 encore utile ? Blender Skills suffit pour les exports ; un connecteur MCP ne servirait qu'à travailler dans une session Blender ouverte.
- [x] Migration du projet (5.7.4) vers UE5.8 (installé le 14/12/2026) ou UE5.9 (sorti le 10/12/2026, Unreal MCP et Unreal Assistant intégrés) : avant ou après le pilote Lapyn ? Compatibilité du plugin UnrealClaude 1.4.5 à vérifier ; sauvegarde du projet sur D: avant toute migration. → Copie testée en 5.9 le 15/12/2026 : 66/66 Blueprints compilent, renommage, import scripté et matériau maître OK (journal). UnrealClaude désactivé dans la copie (remplacé par le MCP officiel). Test PIE : seules erreurs = lock-on sur cible détruite (`UpdateLockOnUIIndicator`), identiques en 5.7 → **migration vers UE5.9 validée par Nico (15/12/2026)**. Reste à migrer le projet principal du dépôt
- [x] Taille de Lapyn en jeu → 1,05 m oreilles comprises (décision du 15/12/2026)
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
| 17/12/2026 | ENEMY-Types — clips d'attaque supplémentaires | Sporgnon : clip `A_Sporgnon_Attack_Spores` ajouté à `anims_sporgnon.json`. Dardelle : os `stinger` ajouté dans `t11_02_rig.py` (pointe de l'abdomen), `gen_anims_dardelle.py` avec HOVER = 0 (vol tenu en jeu par BP_FlyingComponent) + clip `A_Dardelle_Attack_Shoot`. Chaîne rejouée anim_build → t12_01 → export `unreal_skeletal`. Réimport UE : le réimport Interchange d'un SK existant n'apporte pas les clips → clips importés dans `_tmp` puis `consolidate_assets` + renommage (piège dans ART_Pipeline.md). Premier essai en import « animations seules » : échelle 100 de `root` perdue, mobs invisibles ; corrigé par import complet |
| 17/12/2026 | Sporgnon + Dardelle — A à Z (Nico absent, sans validation intermédiaire) | Designs originaux inspirés des références SoM (champignon, guêpe), pas de copie. Concepts Qwen-Image-Edit 2511 sur `blank_1024.png`, 3 graines chacun (~50 s), prompts dans `Art/Source/<Mob>/concept_prompt.txt`, s42 retenue (`concept_<mob>_A.png`). TRELLIS.2 (`147.reference_mesh=["241",0]`, décimation 200 000) : Sporgnon 155 s, Dardelle 72 s, ailes générées et exploitables. Scripts Boss1 copiés (`t01`, `t02`, `t03`, `t05`, `t12_01`) : 1 pièce après soudure, low 8 000 tris / 1,1 m (Sporgnon) et 9 000 tris / 1,18 m de long (Dardelle), bake OptiX 2048 via `bake_maps.py --pack-orm`, QA game PASS. Rig `t11_02_rig.py` avec poids **par zones** (rampes en hauteur/profondeur, sans chaleur : plus fiable pour les ailes fines) ; rig_check unreal PASS. Clips `anims_sporgnon.json` (5) et `anims_dardelle.json` (5, généré par `gen_anims_dardelle.py` : battement d'ailes 4 frames, vol stationnaire dans le canal `haut`). Export `unreal_skeletal` (mêmes options que Lapyn). Import UE5.9 par `AssetImportTask` + `FbxImportUI` → `/Game/Art/Mobs/<Mob>/` (bounds 103×103×110 et 67×118×105 cm), MI sous `M_Master_PBR`. Gameplay : voir Journal_Modifications.md. Non commité |
| 16/12/2026 | Hache1H — import UE5.9 | `AssetImportTask` (static mesh, sans collision ni matériau FBX) → `/Game/Art/Weapons/Hache1H` : `SM_Hache1H` (3 000 tris, 70 cm, pivot à la poignée : Z -16 → 54 cm), `T_Hache1H_BC/N/ORM` (N : flip vert + TC_NORMALMAP, ORM : sRGB off + TC_MASKS), `MI_Hache1H` sous `M_Master_PBR` (BaseColor/Normal/ORM) assignée au slot 0. Sauvegardé. Orientation sur HandGrip_R à caler au jalon COMBAT-Hache1H. Non commité |
| 16/12/2026 | Hache1H — concept à l'export (jalon COMBAT-Hache1H) | Qwen sur toile blanche, 2 graines (environ 50 s) : s42 retenue (hachette à une lame, `Art/Source/Hache1H/concept_hache1h_A.png`) ; s31 = hache double, hors demande (`_B_double.png`). TRELLIS.2 (mêmes réglages que le boss) → `Hache1H_T01.glb`, fidèle. Scripts Boss1 copiés (`t01`, `t02`, `t03`, `t05`) : 70 cm, 1 pièce après soudure, low 3 000 tris, 67 îlots UV, bake OptiX 1024, `M_Hache1H`. QA game PASS (0 bord, 0 recouvrement UV ; couverture UV 21 % seulement, à resserrer si la texture paraît floue). `t06_preparer_export.py` : pivot à la poignée (z = 0,16 m, centre du cuir), exception à « origine au sol » car l'arme s'attache au socket HandGrip_R. Export `unreal` + `mesh_smooth_type=FACE` → `C:\AI\Blender\Hache1H\export\SM_Hache1H.fbx` (232 Ko), réimport propre (3 000 tris, UV, matériau, 2 textures). Orientation à caler dans UE sur l'épée. Piège : `run_prompt.py --copy-to` attend un dossier (un nom en .glb crée un dossier). Non commité |
| 16/12/2026 | Boss1 — concept (nuit, Nico absent) | NoobAI-XL txt2img (`Art/Pipeline/ComfyUI/SoM_NoobAI_txt2img_api.json`, 2 lots de 4) : créatures humanoïdes sombres ou cartoon pauvre → écarté pour les créatures. Qwen-Image-Edit 2511 sur toile blanche (`blank_1024.png`) + description détaillée : 2 concepts réussis (mante trapue jade, lames de quartz, cristaux roses, veines violettes) → `Art/Source/Boss1/concept_boss1_A.png` (retenu) et `_B.png`. Environ 50 s par image. À valider par Nico. Non commité |

Entrees plus anciennes : Docs/Archives/ART_Pipeline_Session_Journal_2026-12.md (garder 5 lignes ici).
