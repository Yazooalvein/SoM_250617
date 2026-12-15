"""T07_05 -- passe la scene en centimetres pour un export UE sans echelle 100 sur l'os root.

Usage : run_in_blender.py --blend SK_Hero_T07_export.blend t07_05_echelle_cm.py -- <blend_out>
Unite scene 0.01, Armature + SK_Hero x100 puis transformations appliquees (mesh et os).
"""
import json
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 0.01
sc.unit_settings.length_unit = "CENTIMETERS"

arm = bpy.data.objects["Armature"]
mesh = bpy.data.objects["SK_Hero"]
# SK_Hero est enfant de l'Armature : on ne scale que le parent (sinon x10000 sur le mesh)
arm.scale = [s * 100.0 for s in arm.scale]
arm.location = [v * 100.0 for v in arm.location]

bpy.ops.object.select_all(action="DESELECT")
for o in (arm, mesh):
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bpy.context.view_layer.update()
dims = [float(d) for d in mesh.dimensions]
pelvis = arm.data.bones["pelvis"].head_local
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "dims": dims, "pelvis": [float(v) for v in pelvis],
                               "arm_scale": [float(s) for s in arm.scale], "saved": out}))
