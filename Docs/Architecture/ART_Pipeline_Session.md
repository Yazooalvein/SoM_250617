# ART-Pipeline — Suivi de mise en place

Doc de travail tenu par Claude Code. Il remplace le doc de session claude.ai à partir du 14/12/2026. Les conventions d'export, le routage des tâches et le flux d'un asset sont dans `Docs/Architecture/ART_Pipeline.md`.

Règles de mise à jour :
- Cocher un test dès qu'il passe, avec la date dans le journal.
- Nouvelle ligne de journal **en haut** du tableau.
- Une décision importante va aussi dans `Docs/Architecture/Decisions.md`.

## Objectif

Claude Code orchestre la production d'assets 3D de SoM avec des outils locaux et gratuits, de l'image de concept à l'asset importé dans UE5.9. Pilote : Lapyn. Coût hors abonnement Claude Pro : 0 €.

## Machine et disques

PC Unreal : Ryzen 7 5800X3D, 32 Go DDR4, RTX 3080 Ti (12 Go de VRAM).

| Disque | Usage dans le pipeline |
| --- | --- |
| C: (187 Go libres au 14/12/2026) | Outils, modèles IA (Ollama, ComfyUI), fichiers de travail du pilote |
| E: | Réservé aux jeux, rien du pipeline |
| D: | Archives et sauvegardes (.blend hors repo, anciennes versions UE) |

Garder au moins 40 Go libres sur C:. Règle GPU : un seul gros occupant de la VRAM à la fois (UE5.9, Ollama, ComfyUI, rig auto).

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
3. **Phase 3 — Pilote Lapyn (environ 5 Go de travail).** De l'image de concept au clip test dans UE5.9 ; rig avec SkinTokens si retenu, sinon AccuRIG. Tests T09 à T12.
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
| 20/12/2026 | Kid Goblin -- boucle auto + rig + 8 clips + import UE (Nico absent puis present) | Reference : capture `Kid Goblin.png` recadree (`refs/kidgoblin_ref.png`, spec `specs/kidgoblin.json`). `auto_gen.py --stage all` : 3 concepts (juge VLM 20/20), vues coherentes, TRELLIS s100, controle maillage OK en ~8 min (ComfyUI ; UE ferme). Humanoide 1,1 m regarde -Y, lance dans la main droite, **centre du corps a x = 0,075** (maillage TRELLIS non centre). Chaine copiee du Loup par `sed` (t01/t02/t03/t05/t12), `prep.sh` 1.1 9000, `bake.sh`, rig `Art/Pipeline/auto/rigs/kidgoblin.py` (17 os : body/body_squash, head+jaw, oreilles, bras 2 segments, jambes 2 segments + pieds, skin auto, 0 sommet sans poids), `Art/Source/KidGoblin/gen_anims_kidgoblin.py` : **8 clips** (Idle, Walk, Run, Attack_Stab, Attack_Sweep, Taunt, Hit, Death ; evenements lance_impact / impact_sol). Convention : os qui pointent vers le bas, pli + = vers l'arriere. QA auto `anim_qa` OK ; planches d'apercu `C:\AI\Blender\KidGoblin\apercus`. Import `import_mob.py` -> `/Game/Art/Mobs/KidGoblin/` (SK, squelette, 8 clips, MI ; **materiau assigne a la main via SkeletalMaterial**, le script ne le fait pas) ; bounds 77 x 56 x 110 cm. Fiche d'animation ajoutee a `Bestiaire_Fiches_Anim.md` (a corriger par Nico). Pas de BP ni d'ABP, pas ajoute a `L_Test_Bestiaire` ; non commite |
| 20/12/2026 | ART-Bestiaire2 — process global : fiches, LoRA, rigs v2, morts reecrites | Demande de Nico (animations / morts generiques) : fiches d'animation (`Docs/Architecture/Bestiaire_Fiches_Anim.md`), rigs enrichis (Loup 19 os, Taupe 14, Boss2 ~30, Chauvesouris 16 ; Blob inchange), clips reecrits pour les 4 (anticipation, tenues, ressorts, morts propres : loup projete sur le flanc + tressaillements, taupe qui s'enfonce dans le sol, Boss2 : lame brisee + pattes qui cedent une a une, chauve-souris en vrille). Chauvesouris regeneree par la boucle complete (juge par paires + vues LoRA Multiple Angles) : nouveau maillage 100x42x80 cm. QA Blender + UE OK (37 acteurs). Maillages Loup/Taupe/Boss2/Blob conserves. Non commite |
| 20/12/2026 | ART-QA — garde-fous automatiques + recherche pipelines | Recherche : la boucle generer/juger/relancer est celle de la litterature (questions oui/non VLM, resampling de graine) ; juge par paires recommande, CLIP/stats = proxys faibles. UniRig ecarte (WSL2 absent, noeud ComfyUI experimental, noms d'os incompatibles avec les clips). Ajoute : `anim_qa.py` (etirement / fige / sol, branche dans rest.sh), `ue/qa_level.py` (37 acteurs OK), scripts versionnes dans `Art/Pipeline/auto/` (rigs/, ue/). Taupe (bras 130 -> ~45 deg) et Boss2 Death (haut x0.5) corriges puis reimportes. A tester ensuite : LoRA Qwen Multiple Angles. Non commite |
| 20/12/2026 | ART-AutoGen — boucle de generation automatique + refonte Loup / Blob / Taupe / Boss2 | Les 4 premiers resultats de la nuit etaient rates (loup a 5 pattes, blob laid, taupe obese, Boss2 sans rapport avec la reference) : cause = prompts texte inventes au lieu de partir des images de reference de Nico, controle visuel trop leger. Nouveau process `Art/Pipeline/auto/` (voir README) : reference -> Qwen-Image-Edit (image d'entree) -> juge VLM local Ollama `qwen2.5vl:7b` (questions oui/non par creature, pas de notes) -> TRELLIS -> `mesh_check.py` (ratios, contacts sol, pieces detachees) -> juge sur 4 rendus, retries automatiques. Resultat : Loup (4 pattes, 49x111x86 cm), Blob (orbe vert brillant 60 cm), Taupe (mince, 55x47x90), Boss2 (face orange hérissee + bras cristallins bleu-vert, 182x140x150) regeneres, rig par skin AUTO Blender (`ARMATURE_AUTO`, `mkrig` modele), memes clips, reimport UE (anciens dossiers supprimes) + mini-map recréée. Chauvesouris et Pretresse non refaites. Non commite |
| 20/12/2026 | Pretresse — asset humanoide (bonus, quota restant) | Planche `3d_models/Nouvelles images/pretresse.png` : vue de face recadree (`Art/Source/Pretresse/pretresse_front.png`) -> TRELLIS.2 (meme workflow), nettoyage avec `min_sommets` 20 000 (retire le haut du baton flottant), low 25 000 tris / 1,7 m, bake OptiX 2048 (2 375 ilots UV, placeholder). Squelette aux noms du Mannequin par `Pretresse/t07_02_squelette.py` (adapte du Hero : mesures sur le haut du corps seulement car la jupe evasee a la largeur des bras ; jambes par proportions, menton a 0,83 H), skin auto `bind_mesh` (jupe liee aux deux cuisses : a reprendre si animee), pas d'animation. Export FBX `--no-anim`, import UE5.9 -> `/Game/Art/Characters/Pretresse/` (`SK_Pretresse`, squelette, `MI_Pretresse`, 92x65x170 cm). Le baton (en haut de la planche) et les poses de test restent a faire. Non commite |
| 20/12/2026 | ART-Bestiaire — 4 mobs + Boss2 (Nico couche, autonome, sans validation) | Références : captures SoM d'origine (`3d_models/Nouvelles images`) : Howler, Pebbler, Green Drop, Blat, Fullmetal Hugger ; designs originaux inspirés (pas de copie). Créatures : **Loup** (Howler), **Taupe** (Pebbler, taupe-hérisson bipède), **Blob** (Green Drop), **Chauvesouris** (Blat), **Boss2** = Gardien de la montagne (crabe-araignée à faux, Fullmetal Hugger). Kid Goblin (humanoïde à hache) non fait : à reprendre. Concepts Qwen-Image-Edit sur `blank_1024.png` (s42 retenue, prompts `Art/Source/<N>/concept_prompt.txt`), TRELLIS.2 (même réglages que Dardelle, 5 générations ~8 min chacune, **ComfyUI lancé à la main et UE fermé**), chaîne Dardelle copiée par `sed` (t01/t02/t03/t05/t12) : low 9 000 (Loup, Taupe), 6 000 (Blob), 8 000 (Chauvesouris), 20 000 (Boss2) tris ; bake OptiX 2048 via `--tool bake_maps` (15 s chacun). Rigs `t11_02_rig.py` par zones (générés, 1 os par patte ; Boss2 : épaule non déformante > faux). Clips par `gen_anims_<n>.py` + nouvelle aide `Art/Pipeline/Blender/anim_lib.py` : Loup 8 (Idle, Walk, Run, Bite, Pounce, Howl, Hit, Death), Taupe 8 (Claw, Dig, Roll...), Blob 6 (Hop, Leap, Spit...), Chauvesouris 6 (Dive, Screech...), Boss2 9 (Walk, Charge, Slash, Slam, Spin, Roar, Hit, Death...). `anim_build.py` : « sol » désormais réglable par clip. Export FBX : **`bake_anim_use_all_actions=True` obligatoire** (sinon UE n'importe qu'un seul clip `SK_X_Anim`). Import UE5.9 par `execute_python` (`AssetImportTask` + `FbxImportUI`, clips renommés `A_*`, `MI_<N>` sous `M_Master_PBR`, matériau assigné via `SkeletalMaterial`) → `/Game/Art/Mobs/<N>/` ; bounds Loup 43×100×86, Taupe 74×79×90, Blob 81×78×60, Chauvesouris 105×67×65, Boss2 256×156×150 cm. Mini-map de test `/Game/Maps/Test/L_Test_Bestiaire` : une zone par créature, un exemplaire par clip en boucle avec son étiquette. Non commité ; aperçus Blender dans `C:\AI\Blender\<N>\apercus` |

Entrees plus anciennes : Docs/Archives/ART_Pipeline_Session_Journal_2026-12.md (garder 5 lignes ici).
