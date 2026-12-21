# usage: mob_prep.sh Nom hauteur tris [min_sommets]  -> import + nettoyage + UV (avant bake), scripts copies de KidGoblin
N=$1; H=$2; T=$3; MINV=${4:-150}
ROOT="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617"; AUTO="$ROOT/Art/Pipeline/auto"
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
B=C:/AI/Blender/$N; S="$ROOT/Art/Source/$N"; TPL="$ROOT/Art/Source/KidGoblin"
mkdir -p $B/textures $B/export $B/renders
[ -f "$S/$N.glb" ] || cp "$(python -c "import json;print(json.load(open('$S/auto/state.json'))['meshes'][0]['glb'])")" "$S/$N.glb"
for f in t01_01_import_rendus t02_nettoyage t03_uv t05_materiau t12_01_preparer_export; do [ -f "$S/$f.py" ] || sed "s/KidGoblin/$N/g" "$TPL/$f.py" > "$S/$f.py"; done
python $R --empty "$S/t01_01_import_rendus.py" -- "$S/$N.glb" $B/SK_${N}_T01_import.blend $B/renders 2>&1 | grep '^@@JSON@@' | cut -c1-400
bash "$AUTO/prep.sh" $N $H $T $MINV
