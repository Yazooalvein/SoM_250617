# usage: prep.sh Name hauteur tris  (t02 + t03)
N=$1; H=$2; T=$3
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
B=C:/AI/Blender/$N; S="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Source/$N"
python $R --blend $B/SK_${N}_T01_import.blend "$S/t02_nettoyage.py" -- $B/SK_${N}_T02_clean.blend $H $T $4 2>&1 | grep '^{' | cut -c1-900
python $R --blend $B/SK_${N}_T02_clean.blend "$S/t03_uv.py" -- $B/SK_${N}_T03_uv.blend 2>&1 | grep '^{' | cut -c1-600
