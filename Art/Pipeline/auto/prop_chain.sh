# Chaine props/armes STATIQUES : glb TRELLIS -> nettoyage -> UV -> bake -> materiau -> FBX statique (SM_<Nom>)
# usage: prop_chain.sh Nom hauteur_m tris [res_bake=1024] [min_sommets=30]
# Modele de scripts : KidGoblin (copies par sed). Sorties : C:/AI/Blender/<Nom>/export/ (SM_<Nom>.fbx + T_<Nom>_BC/N/ORM.png)
N=$1; H=$2; T=$3; RES=${4:-1024}; MINV=${5:-30}
ROOT="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617"; AUTO="$ROOT/Art/Pipeline/auto"
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
B=C:/AI/Blender/$N; S="$ROOT/Art/Source/$N"; TPL="$ROOT/Art/Source/KidGoblin"
mkdir -p $B/textures $B/export $B/renders
# 1) glb source = meilleur mesh du rapport auto_gen
if [ ! -f "$S/$N.glb" ]; then
  G=$(python -c "import json;print(json.load(open('$S/auto/state.json'))['meshes'][0]['glb'])") || exit 1
  cp "$G" "$S/$N.glb"
fi
# 2) scripts du modele KidGoblin (sans ecraser des scripts deja adaptes)
for f in t01_01_import_rendus t02_nettoyage t03_uv t05_materiau; do
  [ -f "$S/$f.py" ] || sed "s/KidGoblin/$N/g" "$TPL/$f.py" > "$S/$f.py"
done
cat > "$S/t12_static.py" <<EOF
# $N : export statique -- SK_$N renomme SM_$N, high et accessoires retires
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
hi = bpy.data.objects.get("SK_${N}_high")
if hi: bpy.data.objects.remove(hi, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("_") or o.type in ("CAMERA", "LIGHT")]:
    bpy.data.objects.remove(o, do_unlink=True)
lo = bpy.data.objects["SK_$N"]; lo.name = lo.data.name = "SM_$N"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "dims": [round(d, 3) for d in lo.dimensions], "tris": len(lo.data.polygons)}))
EOF
echo "== $N t01"; python $R --empty "$S/t01_01_import_rendus.py" -- "$S/$N.glb" $B/SK_${N}_T01_import.blend $B/renders 2>&1 | grep '^@@JSON@@\|rror' | cut -c1-300
echo "== $N prep"; bash "$AUTO/prep.sh" $N $H $T $MINV
[ -f $B/SK_${N}_T03_uv.blend ] || { echo "ECHEC prep $N"; exit 2; }
echo "== $N bake"
python $R --blend $B/SK_${N}_T03_uv.blend --tool bake_maps -- --low SK_$N --high SK_${N}_high --maps normal ao roughness basecolor metallic --res $RES --samples 32 --margin-px 12 --extrusion ${EXTR:-0.02} --out $B/textures --name $N --pack-orm --device GPU --save $B/SK_${N}_T04_baked.blend 2>&1 | tail -3 | cut -c1-400
[ -f $B/SK_${N}_T04_baked.blend ] || { echo "ECHEC bake $N"; exit 3; }
echo "== $N materiau"; python $R --blend $B/SK_${N}_T04_baked.blend "$S/t05_materiau.py" -- $B/SK_${N}_T05_final.blend $B/textures 2>&1 | grep '^@@JSON@@\|{' | cut -c1-300
echo "== $N export"; python $R --blend $B/SK_${N}_T05_final.blend "$S/t12_static.py" -- $B/SK_${N}_T12_export.blend 2>&1 | grep '^@@JSON@@' | cut -c1-300
python $R --blend $B/SK_${N}_T12_export.blend --tool export_asset -- --objects SM_$N --preset unreal --out $B/export/SM_$N.fbx --set mesh_smooth_type=FACE 2>&1 | tail -2 | cut -c1-400
cp $B/textures/T_${N}_BC.png $B/textures/T_${N}_N.png $B/textures/T_${N}_ORM.png $B/export/ 2>/dev/null
ls $B/export
