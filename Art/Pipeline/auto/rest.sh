# usage: rest.sh Name   (t05 materiau, rig, anim_build)
N=$1; n=$(echo $N | tr A-Z a-z)
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
B=C:/AI/Blender/$N; S="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Source/$N"
python $R --blend $B/SK_${N}_T04_baked.blend "$S/t05_materiau.py" -- $B/SK_${N}_T05_final.blend $B/textures 2>&1 | grep '^{' | cut -c1-400
python $R --blend $B/SK_${N}_T05_final.blend "$S/t11_02_rig.py" -- $B/SK_${N}_T11_02_rig.blend 2>&1 | grep '^{' | cut -c1-700
python $R --blend $B/SK_${N}_T11_02_rig.blend "C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/Blender/anim_build.py" -- "$S/anims_$n.json" $B/SK_${N}_T11_04_anims.blend 2>&1 | grep '^{' | cut -c1-1500
# controle automatique des clips (etirement, clip fige, sol) -- code retour 1 si un clip a un probleme
python $R --blend $B/SK_${N}_T11_04_anims.blend "C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/Blender/anim_qa.py" -- "$S/anims_$n.json" $B/qa.json >/dev/null 2>&1; echo "QA $N : $(python -c "import json;d=json.load(open('$B/qa.json'));print('OK' if d['ok'] else 'PROBLEMES', {k:v['problemes'] for k,v in d['clips'].items() if v['problemes']})")"
