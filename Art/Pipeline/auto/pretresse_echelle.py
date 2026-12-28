"""Reexporte la Pretresse avec des os en centimetres (racine a l'echelle 1 dans UE) : necessaire au retargeting.
blender --blend SK_Pretresse_T07_export.blend pretresse_echelle.py -- <sortie.fbx>"""
import sys, json
import bpy

out = sys.argv[sys.argv.index("--") + 1]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == arm or any(m.type == "ARMATURE" for m in o.modifiers))]
arm.name = "Armature"
bpy.context.scene.unit_settings.scale_length = 0.01
for o in [arm] + meshes:
    o.hide_set(False)
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
arm.scale = [s * 100 for s in arm.scale]
arm.location = [v * 100 for v in arm.location]
for o in meshes:
    if o.parent != arm:
        o.scale = [s * 100 for s in o.scale]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
                         mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                         axis_forward="-Z", axis_up="Y", bake_anim=False)
h = max(b.head_local.z for b in arm.data.bones)
print("@@JSON@@" + json.dumps({"os": len(arm.data.bones), "haut_tete": h, "meshes": [m.name for m in meshes]}))
