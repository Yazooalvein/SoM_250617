#!/usr/bin/env bash
# Chaine Hero complete, de l'assemblage tete/corps a l'export FBX pour UE.
# Usage (Git Bash) : bash chaine_hero.sh            -> assemblage (avec greffe_hero.json s'il existe), nettoyage, squelette, skin, export
#                    bash chaine_hero.sh --outil    -> regenere seulement le .blend de l'Outil Greffe
# Ensuite cote UE (Claude, via MCP) : reimport de SK_Hero.fbx + T_Hero_BC.png par-dessus les assets existants (squelette et sockets gardes).
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
B=C:/AI/Blender/Hero
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
run() { python "$R" "$@" 2>&1 | grep -E '^\{|@@JSON@@|"ok"' | tail -n 1; }
cd "$B"
if [[ "${1:-}" == "--outil" ]]; then
  HERO_GREFFE_PREP=$B/SK_Hero_T06_outil_greffe.blend run --blend SK_Hero_T06_corps_import.blend "$S/t06_01_assemblage_col.py" -- $B/SK_Hero_T02_tete_proj.blend $B/unused.blend $B/renders_tmp
  exit 0
fi
echo "1/7 assemblage";  run --blend SK_Hero_T06_corps_import.blend "$S/t06_01_assemblage_col.py" -- $B/SK_Hero_T02_tete_proj.blend $B/SK_Hero_T06b_assemblage.blend $B/renders_t06b
echo "2/7 nettoyage";   run --blend SK_Hero_T06b_assemblage.blend "$S/t07_01_nettoyage.py" -- $B/SK_Hero_T07_01_clean.blend $B/textures
# epaules a 36 cm et axe au milieu du volume (22/12) : ajoute aux reperes ecrits par l'assemblage
python -c "import json; p='SK_Hero_reperes.json'; d=json.load(open(p)); d.update(epaule_x=0.18, axe_centre=True); json.dump(d, open(p,'w'))"
echo "3/7 squelette";   run --blend SK_Hero_T07_01_clean.blend "$S/t07_02_squelette.py" -- $B/SK_Hero_T07_02_squelette.blend
echo "3b  doigts";        run --blend SK_Hero_T07_02_squelette.blend "$S/t07_06_doigts.py" -- $B/SK_Hero_T07_02b_doigts.blend
echo "4/7 skin";        run --blend SK_Hero_T07_02b_doigts.blend --tool bind_mesh -- --armature Armature --meshes SK_Hero --limit 4 --save $B/SK_Hero_T07_03_skin.blend
echo "5/7 preparation"; run --blend SK_Hero_T07_03_skin.blend "$S/t07_04_preparer_export.py" -- $B/SK_Hero_T07_export.blend
echo "6/7 centimetres"; run --blend SK_Hero_T07_export.blend "$S/t07_05_echelle_cm.py" -- $B/SK_Hero_T07_export_cm.blend
echo "7/7 export FBX";  run --blend SK_Hero_T07_export_cm.blend --tool export_asset -- --objects Armature SK_Hero --preset unreal_skeletal --no-anim --out $B/export/SK_Hero.fbx --set mesh_smooth_type=FACE use_armature_deform_only=False add_leaf_bones=False apply_scale_options=FBX_SCALE_NONE
cp textures/T_Hero_BC.png export/T_Hero_BC.png
echo "termine : $B/export/SK_Hero.fbx"
