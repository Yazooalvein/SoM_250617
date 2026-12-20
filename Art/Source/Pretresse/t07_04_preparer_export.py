# Pretresse T07 etape 4 -- .blend d'export de SK_Pretresse (copie) : high, lumieres et cameras retires, pose de repos
# Usage : run_in_blender.py --blend SK_Pretresse_T07_03_skin.blend t07_04_preparer_export.py -- <blend_sortie>
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
for o in [o for o in bpy.data.objects if o.name != "SK_Pretresse" and o.name != "Armature"]:
    bpy.data.objects.remove(o, do_unlink=True)
arm = bpy.data.objects["Armature"]
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
lo = bpy.data.objects["SK_Pretresse"]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "objets": [(o.name, o.type) for o in bpy.data.objects],
      "os": len(arm.data.bones), "materiaux": [m.name for m in lo.data.materials],
      "tris": sum(len(p.vertices) - 2 for p in lo.data.polygons)}))
