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
| 15/12/2026 | Hero provisoire (T01-T07) | Qwen-Image-Edit 2511 GGUF : planches corps (col roulé) et tête séparées ; TRELLIS.2 ×2 ; visage reprojeté ; StdGEN essayé puis abandonné ; tête greffée dans le col (`t06_01`), placement réglé par Nico dans l'**Outil Greffe** (`Outil_Greffe.bat` → `greffe_hero.json`). Nettoyage 30K tris, squelette noms UE Mannequin, skin auto, export FBX depuis une scène en cm (sinon os root ×100 dans UE). Chaîne complète : `bash Art/Source/Hero/chaine_hero.sh`. UE : retarget à l'exécution depuis un Manny invisible (`RTG_Manny_To_Hero`, `ABP_Hero_RetargetFromParent`), composant `HeroVisual` dans `BP_SoM_HeroCharacter`, sockets `HandGrip_R/L`. **Validé PIE par Nico** ; reste un décalage tête/col en posture épée (dette ANIM-Pass1) |
| 15/12/2026 | Migration du projet principal | Sauvegarde 5.7 sur `D:\Sauvegardes_SoM\SoM_250617_UE574_2026-12-15`, `.uproject` passé en 5.9 (commit `8d4a507`), 66/66 BP compilent. Lapyn de la copie reporté : ancien `SK_Lapyn` consolidé dans le nouveau (acteur de NewMap suivi), anciens assets supprimés (Phong, Physics Asset), nouveaux rangés dans `/Game/Art/Mobs/Lapyn/` (commit `4ca68ee`). Le pipeline importe désormais par script dans le projet |
| 15/12/2026 | Migration UE5.9 validée | PIE de `NewMap` dans la copie 5.9 : 3 × 124 Blueprint Runtime Errors dans `BP_SoM_PlayerController.UpdateLockOnUIIndicator` (cible verrouillée détruite : `OnLockableTargetDied` → `HandleTargetDeath` non branché, pas de garde `IsValid(CurrentTarget)`) + avertissement `HandGrip_R` (ennemis sans Skeletal Mesh). Mêmes erreurs reproduites par Nico en 5.7 → aucune régression due à la migration. **Migration validée par Nico.** Prochaine étape : migrer le projet principal (dépôt) vers 5.9 |
| 15/12/2026 | Lapyn — veines et croc | Retour Nico : veines violettes du concept absentes. Cause : TRELLIS.2 ne les a pas générées (texture brute : violet seulement aux yeux, 0,31 % des pixels) ; croc peint mauve au lieu de blanc. `t12_02_veines.py` : bake EMIT d'un masque procédural en espace objet (pose de repos) → R = veines (Voronoi distance-aux-arêtes déformé, arêtes cassées par un bruit, limité à des plaques), G = croc (ellipse X/Z devant y < -0,398 : une boîte débordait sur les lèvres) ; composition numpy : BC (veines violettes hors yeux, croc blanc), ORM (croc moins rugueux, sans AO), nouveau `T_Lapyn_E` (masque d'émission). Originaux copiés dans `textures_avant_veines\`. 1er essai : grillage sur toute la tête (7,7 %) → resserré à 0,94 %. Rendus `C:\AI\Blender\Lapyn\renders_veines\`, blend `SK_Lapyn_T12_02_veines.blend`. Copie UE5.9 : BC/ORM réimportées, `T_Lapyn_E` (sRGB off, Masks) ; `M_Master_PBR` reçoit une émission optionnelle (switch statique `UseEmissive` à false par défaut, `Emissive` R × `EmissiveColor` × `EmissiveStrength` = 8) ; `MI_Lapyn` l'active. FBX non réexporté (géométrie inchangée). Validé par Nico le 15/12/2026 |
| 15/12/2026 | Test UE5.9 — matériau maître PBR | Demande Nico : corriger le matériau. Créé par script dans la copie : `/Game/Art/Materials/M_Master_PBR` (paramètres `BaseColor` Color, `Normal` Normal, `ORM` Masks → R AO, G rugosité, B métal ; Used with Skeletal Mesh). 1er essai en échec de compilation : `/Engine/EngineMaterials/DefaultTexture` et `DefaultWhite` n'existent pas en 5.9 → défauts remplacés par `DefaultDiffuse`, `FlatNormal`, `DefaultDiffuse_TC_Masks`. Compile OK (206 instr. pixel, 3 échantillons). `MI_Lapyn` (BC, N, ORM) assignée au slot `M_Lapyn` du `SK_Lapyn` de test, sauvegardé. Capture comparée à l'import manuel : fourrure mate avec AO au lieu du rendu brillant Phong. OK. `M_Lapyn_Bouche` (couleur unie) laissé en Phong |
| 15/12/2026 | Test UE5.9 — import scripté | Dans la copie UE5.9, par MCP (`EditorToolset.SkeletalMeshToolset.ImportFile` + `TextureToolset.ImportFile`, enchaînés en Python) → `/Game/Art/Test/Lapyn_Import/` : `SK_Lapyn.fbx` (matériaux oui, textures non, animations oui, **Physics Asset non**) + `T_Lapyn_BC/N/ORM.png`. Ensuite par script : clips renommés `A_Lapyn_*`, N = Flip Green + Normalmap + sRGB off, ORM = sRGB off + Masks, MI `M_Lapyn` branché (BC, N), sauvegardé. Comparaison avec l'import manuel : identique (11 os, 5 934 sommets, bounds, 2 slots, 5 clips aux mêmes durées et images). L'import manuel ne peut donc plus servir d'argument contre UE5.9. **Constat** : Interchange crée les matériaux comme instances de `FBXLegacyPhongSurfaceMaterial` (BC + N seulement) ; dans l'import manuel 5.7 aussi, l'ORM n'est branché nulle part (rugosité/AO perdus, texture jamais chargée). Correctif proposé : un matériau maître PBR (BC, N, ORM) et une instance par asset, branchés par script |
| 15/12/2026 | Test UE5.9 — audit et renommage | Copie `SoM_250617_UE59` (sur C:, hors git ; UnrealClaude désactivé, PythonScriptPlugin activé) ouverte dans UE5.9 ; MCP officiel joignable sur `http://127.0.0.1:8000/mcp` (serveur `unreal59` de Claude Code), Python éditeur exécutable. Audit : 66/66 Blueprints (BP, widgets, AnimBP) compilent sans erreur ni avertissement. Log de chargement : avertissement `FSoM_SpellData` sur `BP_Spell_Base` déjà présent en 5.7 (pas dû à la migration) ; matériau `M_LP_RPGWepons_01` (Dev/SandBox) non compilé en SM6 ; navmesh recréé, mise en page éditeur réinitialisée. Renommage par Claude Code via Python (`AssetTools.rename_assets`) : `SK_LapynArmature_A_Lapyn_*` → `A_Lapyn_*` (5 clips), squelette conservé, 0 redirecteur, 0 référenceur, sauvegardé dans la copie. Test réussi. Assets sauvés en 5.9 non réutilisables en 5.7 : rien de la copie ne revient dans le dépôt tant que le projet principal reste en 5.7 |
| 15/12/2026 | T12 — import UE5.7 OK | Import manuel dans `/Game/Art/Mobs/Lapyn/` (Interchange, 8 554 tris, 11 os, `root` en tête, sans erreur). Textures M/R/AO importées en trop → à supprimer (contenues dans ORM). Lapyn flotte dans l'éditeur d'animation et du Skeletal Mesh : faux problème, le sol de prévisualisation suit le bas des bounds (`Approx Size` 138×120×177 pour 109×97×105 réels, gonflées probablement par le Physics Asset auto). Mesure du FBX : point bas à 0 ± 2 mm sur toutes les frames. Posé dans un niveau à Z = 0 : au sol, OK. Reste : alléger ou supprimer `SK_Lapyn_PhysicsAsset` ; renommer les séquences `SK_LapynArmature_A_Lapyn_*` → `A_Lapyn_*` reporté après la migration UE5.9, pour tester si Claude Code peut le faire (décision de Nico). **Phase 3 complète.** |
| 15/12/2026 | T12 — export FBX | `t12_01_preparer_export.py` → `C:\AI\Blender\Lapyn\SK_Lapyn_T12_export.blend` (objet armature renommé `Armature` pour éviter l'os racine parasite, high retiré, pose de repos). Export `unreal_skeletal` + `mesh_smooth_type=FACE`, `use_armature_deform_only=False` (sinon `root` et `body` disparaissent), `add_leaf_bones=False`, `bake_anim_use_all_actions=True` → `C:\AI\Blender\Lapyn\export\SK_Lapyn.fbx` (1,1 Mo). Réimport Blender vierge : 11 os, racine unique `root`, 8 554 tris, 1,091 × 0,967 × 1,05 m, 2 matériaux, 5 prises `Armature|A_Lapyn_*`. Plugin Python Editor Script absent du projet → import UE fait à la main par Nico (décision du 15/12/2026), dossier `/Game/Art/Mobs/Lapyn/`. Import UE fait par Nico. |
| 15/12/2026 | T11 — mort refaite | Retour Nico : la mort ne doit pas basculer sur le flanc mais s'affaler, oreilles tombantes, presque écrasé au sol en s'étalant. A_Lapyn_Death refait (48 f, au sol f22) : recul, sursaut, effondrement sur place (écrasement 0,68 puis 0,72 après retour Nico « trop écrasé » ; 1er essai 0,5), mâchoire entrouverte, oreilles qui pendent le long de la tête aplatie. Corrections du pipeline : (1) écrasement ancré au sol et non au pivot de l'os (sinon la créature écrasée flotte de quelques cm) ; (2) nouvel os `body_squash` (enfant de `body`) qui porte seul l'écrasement : `body` = mouvement seul, sans échelle ; oreilles, mâchoire et queue restent enfants de `body` et sont déplacées avec la surface écrasée par `anim_build.py` (avant : elles héritaient de l'échelle non uniforme, s'allongeaient de 35 % et se cisaillaient, mal géré par l'export FBX) ; (3) répartition du pli des oreilles réglable par clip. rig_check PASS. Tous les clips reconstruits. T11 validé par Nico le 15/12/2026 |
| 15/12/2026 | T11 — mâchoire et animations | Demande Nico : mâchoire ouvrable pour les attaques + méthode pour que Claude fasse rig et animation. Bouche fermée (simple relief sculpté) → `t11_05_bouche.py` : fente découpée le long du pli des lèvres en passant sous le croc (qui reste en haut), cavité en éventail avec matériau `M_Lapyn_Bouche` (couleur unie, pas de rebake), 8 554 tris → `SK_Lapyn_T11_02_bouche.blend`. Os `jaw` ajouté (`t11_02_rig.py`, rotation X locale + = ouvre, vérifié par mesure) ; bords de la lèvre du bas marqués à la découpe (sinon pointes étirées) → `SK_Lapyn_T11_03_rig.blend`, rig_check PASS, 10 os. Méthode d'animation (Decisions.md) : `Art/Pipeline/Blender/anim_build.py` + `anim_preview.py`, clips dans `Art/Source/Lapyn/anims_lapyn.json`. 5 clips du socle mob : A_Lapyn_Idle (boucle 2 s), A_Lapyn_Hop (boucle 0,8 s), A_Lapyn_Attack_Bite (40 f, impact f18), A_Lapyn_Hit (18 f), A_Lapyn_Death (45 f, couché sur le flanc) → `SK_Lapyn_T11_04_anims.blend`. Aperçus MP4 + planches dans `C:\AI\Blender\Lapyn\apercus_anims\`. Corrigé en route : roll de jaw inversé ; mort en équilibre sur une oreille (canaux d'oreille par côté ajoutés). Validé par Nico avec la mort refaite (ligne au-dessus) |
| 15/12/2026 | T11 — rig Lapyn | Rig fait à la main par script, sans auto-rigger (Lapyn = tête seule : AccuRIG vise les humanoïdes, SkinTokens inutile ici). `t11_01_analyse.py` (axes des oreilles mesurés par tranches), `t11_02_rig.py` → `C:\AI\Blender\Lapyn\SK_Lapyn_T11_01_rig.blend` : armature `Armature_Lapyn`, 9 os (root non déformant au sol ; body ; ear_01..03_l/_r ; tail). Skinning par chaleur des os, puis queue rigide à 100 % sur tail, poids des oreilles atténués sous leur base (le surplus revient à body), 4 influences max. Lapyn regarde -Y : _l = +X. Roll des oreilles aligné vers l'avant (pli symétrique). rig_check (profil unreal) : PASS, 0 sommet sans poids, 0 poids sur root ; seul avertissement : pas de noms Mannequin (attendu, retarget UE impossible, animations propres à Lapyn). `t11_03_poses.py` : planche de 7 poses (`renders_t11\T11_planche_poses.png`) sans déchirure ; léger pli à la base d'une oreille pliée à 90°. Pas de GPU utilisé. Remplacé par la version avec mâchoire (lignes au-dessus) |
| 15/12/2026 | Carte du pipeline | `Docs/Architecture/ART_Pipeline_Map.html` : carte mentale (5 étapes, modèle local, règles, avancement par phase), état au 15/12/2026. Aussi publiée en artifact claude.ai |
| 15/12/2026 | T10 — fin | Taille choisie par Nico dans Blender parmi 0,9 / 1,05 / 1,2 m : 1,05 m. `t10_08_echelle.py` (low et high, facteur 1,7487) → `C:\AI\Blender\Lapyn\SK_Lapyn_T10_final.blend` : 1,091 × 0,967 × 1,05 m, origine au sol au centre, 8 444 tris, QA game PASS. T10 OK. Non commité |
| 15/12/2026 | T10 — queue et taille | L'« appendice » retiré était la queue, mal générée (tige fine d'environ 28 cm au lieu d'une touffe). Nico fournit une référence : pompom touffu à l'arrière, mi-hauteur basse. `t10_07_queue.py` : moignon retiré aussi sur le high (763 sommets) ; queue high = cœur bruité + 200 touffes couchées, fusionnées par remaillage voxel, lissées, grain fin (50 020 tris) ; queue low = sphère de 520 tris, pièce séparée (un os de queue en T11). Chaîne relancée : UV (243 îlots, 6 faces UV nulles corrigées dans `t10_03`), bake OptiX, matériau. QA game : PASS, 8 444 tris, 2 pièces. Piège corrigé : des images `T_Lapyn_*` déjà présentes dans le .blend → le bake écrit `.001` et le matériau recharge les anciennes textures ; `t10_03` les retire désormais avant le bake. Taille : 0,6 m jugé trop petit ; 3 variantes ouvertes dans Blender pour Nico. Fichier courant : `C:\AI\Blender\Lapyn\SK_Lapyn_T10_10_final.blend`. Non commité |
| 15/12/2026 | T10 — nettoyage Lapyn | Scripts `Art/Source/Lapyn/t10_01` à `t10_06`, fichiers de travail dans `C:\AI\Blender\Lapyn\`. **High** (source du bake) : coutures glTF soudées, appendice retiré, trous bouchés, topologie réparée, 190 568 tris. **Low** `SK_Lapyn` : décimation à 7 924 tris, 0,62 × 0,49 × 0,60 m, origine au sol au centre, maillage fermé. 1er essai (décimation du mesh texturé) : QA en échec, 28,5 % de recouvrement UV → méthode refaite. UV : dépliage direct = 795 îlots (relief de fourrure) ; dépliage sur une copie lissée puis recopie = 192 îlots. Bake Cycles OptiX high → low 2048 px : `T_Lapyn_BC`, `T_Lapyn_N`, `T_Lapyn_ORM` (AO, rugosité, métal). Matériau `M_Lapyn` branché. Moignon de l'appendice resté collé sous l'arrière : retiré sur le low (`t10_06`), trou fermé en éventail. QA game : PASS (0 bord, 0 non-manifold, 0 normale incohérente, recouvrement UV 0,04 %, 0 face UV nulle). Rendus 4 angles conformes ; reste une petite étoile de bouchage en bas à l'arrière et un creux d’origine au centre du dessous. Échelle 0,6 m provisoire. Validé par Nico avec la mort refaite (ligne au-dessus) |
| 15/12/2026 | T09 — génération Lapyn | Concept v02 (tête autonome, fond uni ; Lapyn est une tête seule par design, l'objection « pas de corps » sur v01 était une erreur). 3 échecs avant réussite : maillage brut de 112 M faces (contre 6 M pour la hache, tête ronde à fourrure) ; le bake (node 147) reprojette sur ce maillage brut via `reference_mesh` → BVH > 5 Go → manque de VRAM (essais 1 et 3, jusqu'à 24 min par débordement en RAM) ; upsample < 1024 refusé par le node (essai 2). Correctif : `--set '147.reference_mesh=["241",0]'` (référence = maillage remaillé) + décimation intermédiaire 200 000. Réussi en 169 s, pic 12,0 Go : 199 981 tris, 3 textures, UV → `Art/Source/Lapyn/SK_Lapyn_T09_raw.glb`. Rendu : silhouette fidèle (tête ronde, oreilles, yeux, dent) ; un appendice fin non voulu à l'arrière-bas (ombre du concept ?) ; moustaches absentes. `run_prompt.py` : options `--set` et affichage des nodes rejetés. Validé par Nico le 15/12/2026 |
| 14/12/2026 | Concept Lapyn v01 | Reçu (Leonardo, 1024 px), rangé dans `Art/Source/Lapyn/Lapyn_concept_v01.jpg`. Non retenu pour T09 : tête seule en gros plan, oreilles coupées par le cadre, pas de corps (rig impossible en T11), fond gris texturé, signature en bas à droite. Concept plein corps demandé à Nico. Non commité |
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
