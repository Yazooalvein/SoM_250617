N=$1
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
B=C:/AI/Blender/$N
mkdir -p $B/textures
python $R --blend $B/SK_${N}_T03_uv.blend --tool bake_maps -- --low SK_$N --high SK_${N}_high --maps normal ao roughness basecolor metallic --res 2048 --samples 48 --margin-px 16 --extrusion 0.02 --out $B/textures --name $N --pack-orm --device GPU --save $B/SK_${N}_T04_baked.blend 2>&1 | tail -3 | cut -c1-700
