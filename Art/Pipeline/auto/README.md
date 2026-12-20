# auto_gen -- boucle de generation 3D automatique (sans Claude dans la boucle)

`python auto_gen.py specs/<nom>.json [--stage concept|mesh|all]` :
1. **Concept** : Qwen-Image-Edit part de l'image de REFERENCE (`refs/<nom>_ref.png`, recadree depuis les captures de Nico), 3 candidats par tour, 3 tours max.
2. **Juge VLM** (Ollama `qwen2.5vl:7b`) : questions oui/non propres a la creature (`checks` du spec) + nb de pattes + "single creature". Les NOTES 0-10 d'un 7B sont trop genereuses (il notait 8/10 un Boss2 qui ne ressemblait pas) : seules les questions precises filtrent. Une correction de prompt (`fix`) est ajoutee au tour suivant.
3. **TRELLIS** sur le meilleur concept (2 graines, puis le 2e concept).
4. **Controle maillage** (`mesh_check.py`, Blender) : ratios largeur/hauteur et profondeur/hauteur, contacts au sol (pattes), pieces detachees, 4 rendus -> juge VLM (tolerance 1 question ratee).
5. Rapport : `Art/Source/<Nom>/auto/rapport.md`, `state.json`, planches. Le meilleur glb est en tete de `meshes`.
ComfyUI et Ollama ne tournent jamais ensemble (VRAM 12 Go) : le script arrete l'un avant l'autre. Fermer UE avant de lancer.
Lancer plusieurs creatures : `bash run_all.sh` (journal `run_all.log`).
Suite manuelle (Claude ou Nico) : copier le glb en `Art/Source/<N>/<N>.glb`, puis `prep.sh` (t01-t03) -> `bake.sh` -> rig `t11_02_rig.py` -> `rest.sh` -> `export.sh` -> import UE (`execute_python`). Les .sh contiennent des chemins absolus de cette machine.
Premier bilan (20/12/2026) : Loup, Blob, Taupe valides des le 1er tour (~12 min chacun) ; Boss2 : 3 tours de concept (~25 min).
Limites : le VLM ne juge pas bien la "beaute" ; le controle de contacts au sol rate les pieds tres proches (Taupe : 1 contact pour 2 pieds -> `contacts_expected` mis a null recommande).

## Contenu versionne (20/12/2026)
- `prep.sh` / `bake.sh` / `rest.sh` / `export.sh` : chaine Blender (nettoyage+UV, bake, materiau+rig+clips+**QA**, export FBX avec toutes les actions).
- `rigs/` : generateurs de `t11_02_rig.py` (`mkrig.py` = modele ; `*2.py` / `boss2b.py` / `blob.py` = versions utilisees).
- `ue/import_mob.py` (import FBX + textures + MI, a lancer via `execute_python` avec `NAME`), `ue/mk_level.py` (mini-map : sol solide, lecture en boucle reglee sur le composant), `ue/qa_level.py` (controle UE).

## Garde-fous automatiques
- `Art/Pipeline/Blender/anim_qa.py` (appele par `rest.sh`) : par clip, deplacement max (clip fige), etirement des aretes en pose (p99,9 > 2,2 ou max > 6 = bras-ruban), z min (penetration du sol). Seuils surchargeables dans le spec JSON (cle `qa`), `"air": true` sur un clip aerien. Il a detecte le bras de la taupe (rapport 3,8) et la mort du Boss2 (-19 % sous le sol) : corriges en reduisant les amplitudes.
- `ue/qa_level.py` : chaque acteur de `L_Test_Bestiaire` a un mesh, un materiau, une animation en boucle et une pose qui change (echantillonnee a 20/40/60/80 %). Aurait detecte "aucune animation".

## Etape "vues" (20/12/2026, LoRA Multiple Angles)
`--stage views` (inclus dans `all`) : departage par PAIRES (deux ordres, vainqueur seulement si coherent) les 2 meilleurs concepts, puis genere les vues de cote et de dos du meilleur par Qwen-Image-Edit + LoRA `qwen-image-edit-2511-multiple-angles-lora` (Apache-2.0, prompt `<sks> right side view eye-level shot medium shot`), et un juge verifie la coherence des 3 vues (meme creature, dos plausible, membres identiques). Concept incoherent -> concept suivant. Resultat Chauvesouris : vues coherentes du 1er coup. TRELLIS.2 ne prend qu'une image : les vues servent au juge et a Nico, pas a la reconstruction.
## Rigs v2 et animation (20/12/2026)
Rigs enrichis (cou, machoire, queue 3 segments, pattes 2 segments, crete, faux 3 segments, ailes 2 segments + membrane) generes par `rigs/*.py`. Clips ecrits d'apres `Docs/Architecture/Bestiaire_Fiches_Anim.md` (`Art/Source/<N>/gen_anims_<n>.py`), avec `anim_lib.onde/pose` et les ressorts de `anim_build.py` (suivi). Blob inchange (valide).
