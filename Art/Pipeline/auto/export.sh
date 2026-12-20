N=$1
R=C:/Users/nmarc/.claude/plugins/cache/blender-agent-skills/blender-agent-skills/2.0.0/skills/blender-core/scripts/run_in_blender.py
B=C:/AI/Blender/$N; S="C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Source/$N"
mkdir -p $B/export
python $R --blend $B/SK_${N}_T11_04_anims.blend "$S/t12_01_preparer_export.py" -- $B/SK_${N}_T12_export.blend 2>&1 | grep '^{' | cut -c1-500
python $R --blend $B/SK_${N}_T12_export.blend --tool export_asset -- --objects Armature SK_$N --preset unreal_skeletal --out $B/export/SK_$N.fbx --set mesh_smooth_type=FACE use_armature_deform_only=False add_leaf_bones=False bake_anim_use_all_actions=True 2>&1 | tail -2 | cut -c1-600
cp $B/textures/T_${N}_BC.png $B/textures/T_${N}_N.png $B/textures/T_${N}_ORM.png $B/export/
ls -la $B/export
