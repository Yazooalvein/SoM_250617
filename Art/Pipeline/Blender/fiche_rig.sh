#!/usr/bin/env bash
# Greffe + squelette + skin + poses de test d'un heros "fiche".
# bash Art/Pipeline/Blender/fiche_rig.sh <corps.glb> <tete.glb> <greffe.json> <dossier_travail>   (FICHE_BRUT=1 : corps de base)
set -e
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; P="$(cygpath -m "$PWD")"; H="$P/Art/Source/Hero"; T="$P/Art/Pipeline/Blender"; mkdir -p "$4/greffe"; W="$(cygpath -m "$(cd "$4" && pwd)")"
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
"$B" -b -P "$T/fiche_greffe.py" -- "$1" "$2" "$W/greffe" "$3" 2>&1 | grep -E "TRIS|Traceback|Error" || true
"$B" -b "$W/greffe/Hero_fiche.blend" -P "$T/fiche_rig_prep.py" -- "$W/rig_01.blend" "$W/greffe/T_Hero_fiche_BC.png" 2>&1 | grep -E "PREP|Error" || true
( cd "$W"; python "$R" --blend rig_01.blend "$H/t07_02_squelette.py" -- "$W/rig_02.blend" | grep -c '"ok": *true' ; if [ "$SANS_DOIGTS" = 1 ]; then cp rig_02.blend rig_02b.blend; else python "$R" --blend rig_02.blend "$H/t07_06_doigts.py" -- "$W/rig_02b.blend" | grep -c 'ok'; fi
  python "$R" --blend rig_02b.blend --tool bind_mesh -- --armature Armature --meshes SK_Hero --limit 4 --save "$W/rig_03.blend" | grep -E 'unweighted' | cut -c1-300 )
"$B" -b "$W/rig_03.blend" -P "$T/fiche_skin_tete.py" -- "$W/rig_03b.blend" 2>&1 | grep -E "TETE|Error" || true
rm -rf "$W/poses"; ( cd "$W"; python "$R" --blend rig_03b.blend "$H/t07_03_poses_test.py" -- "$W/poses" | grep -c 'ok' )
/c/AI/ComfyUI/python_embeded/python.exe -I - "$W" <<'PY'
import sys
from PIL import Image
W = sys.argv[1]
c = Image.new('RGB', (3840, 1536), (190, 190, 195))
def bg(p):
    im = Image.open(p).convert('RGBA'); b = Image.new('RGBA', im.size, (190, 190, 195, 255)); b.alpha_composite(im); return b.convert('RGB').resize((768, 768))
for i, n in enumerate(('face', 'profil', 'dos', 'quart', 'tete_face')): c.paste(bg(f'{W}/greffe/greffe_{n}.png'), (i * 768, 0))
for i, n in enumerate(('poseA_face', 'poseA_34', 'poseB_face', 'poseB_34', 'poseB_profil')): c.paste(bg(f'{W}/poses/{n}.png'), (i * 768, 768))
c.save(W + '/planche.png')
PY
