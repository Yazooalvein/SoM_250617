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
| 28/12/2026 | Recit lot 3 : fee + forgeron nain (personnages riges) | Concept en pose T obligatoire (sinon membres soudes aux vetements) ; decimation TRELLIS en gardant ses textures (pas de rebake) ; rigs et clips `lot3_rig.py`, import `ue/import_lot3.py` |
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
| ACE-Step 1.5 (musique) | Adopté pour maquettes | Évalué le 20/12 : bon style, mixage irrégulier ; voir Journal |
| MiniMax H3 | Écarté | Modèle vidéo, poids exclus dans l'UE |

## Journal

| Date | Étape | Résultat |
| --- | --- | --- |
| 31/12/2026 (nuit) | PNJ V2 : Pretresse (bras longs), Forgeron, Artificier -- REFUSES par Nico ("pas fou"), non refaits (persos secondaires) | Chaine courte `Art/Pipeline/pnj_v2/`, sans intervention, environ 1 h. Importes dans `/Game/Art/Characters/*_V2` avec IK, RTG et 5 anims d'essai ; persos en jeu non remplaces, rien de commite, pas teste en PIE. Cause de couleur delavee trouvee : profils gauche / droite inverses. Restent : jupe de la Pretresse peu mobile, pointes au bord de la cape de l'Artificier. Gros plans dans UE : visages et bottes mauvais -> tableau des erreurs dans ART_Pipeline.md. RAM : 2 taches de fond arretees par Claude Code -> generations au premier plan. |
| 23/12/2026 (après-midi) | Suite V2 : retouches, 12 derniers props, sols, héros candidat | Charrette (une roue), ArbreMortB, fontaine corrompue (6 racines) ; RocheGrosse, AmasPierres, Souche, PilierEnfoui, Caisse, CaisseBrisee, TorcheMurale, TorchePied, Brasero (éteints), Panneau, TasFoin, TenteLambeaux ; sols `M_V2_Sol` anti-répétition (couleur seule, pas de normal map) ; héros `SM_Hero2_Proto` (statique, **non branché**, vêtements = coques projetées, `hero_build.py`). RAM : 1 tâche de fond arrêtée par Claude Code, puis 1024 partout. V2 validées le 23/12 ; héros refusé. Fontaine V2 en jeu (`ue_fontaine_v2.py`, Nanite coupé : matériau à découpe). |
| 26/12/2026 (nuit) | Bestiaire cendre / sable : 11 créatures (dont boss Fauve rayé et Artificier, drone), sabre, bombe — à valider par Nico | Style Seiken vif (un premier lot sombre rejeté, dans `Art/Source/_Essai_Souls/`). Texte seul (`night/make_specs_c2.py`), rigs communs `rigs/c2_*.py` (5 clips chacun), ennemis de test `ue/c2_enemies.py` (BP_Enemy_*, copies Sporgnon / Dardelle), carte `L_Test_CendreSable`, PIE auto `ue/c2_pie.py` : les 11 approchent et attaquent. Non faits : bombes et AOE du boss, explosion de la Calebrasille, sons, équilibrage. Retouches du 26/12 : Faucharde (corps lisse, rig `spider4`), Piaf (bec unique), Artificier (humain adulte, rig `adult` avec cape, sabre ressoudé) ; réimport par `ue/c2_refresh.py`. Acceptés comme placeholders. |
| 23/12/2026 (nuit) | V2 des props, végétation et armes niveau 2 (marques du cataclysme mana) | Scripts `Art/Pipeline/auto/v2/` ; assets dans `/Game/Art/_V2/`, comparaison V1 / V2 dans `L_Test_V2`, planches `Art/Source/_V2_planches/`. 13 props (dont 2 fontaines, corrompue dérivée du maillage de la sacrée), 9 végétaux en géométrie (`veg.py`), 7 armes niveau 2 + flèche. RTX 3080 Ti : TRELLIS à 1536 sature la RAM (arrêt à 03 h 50) -> 1024 par défaut. Validées le 23/12, V1 gardées. |
| 22/12/2026 | Fontaines corrompue / sacrée (`Prop_FontaineCorrompue`, `Prop_FontaineSacree`) | Concepts nettoyés par Qwen, TRELLIS essai 100 pour les deux (choix validés par Nico), 12 000 tris, 1,50 m ; aperçu de la transition : `Art/Source/Prop_FontaineSacree/apercu_transition.py` -> `C:/AI/Blender/Fontaine_transition/` (à valider). Corrompue : carte de normales du bake à l'envers à 37 % -> remplacée par une normale plate, AO relevée (retouche hors `prop_chain.sh`, à refaire si l'asset est regénéré). Puis (validé par Nico) : vasques recalées (`t13_recalage.py`), import UE, `M_Fontaine` / `M_FontaineEau` / `M_FontaineEclats` (`Art/Source/Prop_FontaineSacree/ue_fontaine_materiaux.py`), transition 2,5 s dans `BP_Fountain_Actor` (PlayActivation / ShowSacred). Testé en PIE sur `L_Boss1Test` ; validé par Nico le 22/12. |

Entrees plus anciennes : Docs/Archives/ART_Pipeline_Session_Journal_2026-12.md (garder 5 lignes ici).
