# FauveObsidienne T12 etape 1 (copie du script Lapyn) -- preparer le .blend d'export de SK_FauveObsidienne (copie, la source n'est pas touchee)
#   - objet armature renomme "Armature" : UE l'ignore a l'import, l'os "root" devient la racine
#     (sinon le nom de l'objet devient un os racine parasite)
#   - SK_FauveObsidienne_high retire (source de bake uniquement)
#   - pose de repos : aucune action active pendant l'export du mesh ; les clips restent en fake user
#   - rapport : objets, os, actions, materiaux
# Usage : run_in_blender.py --blend SK_FauveObsidienne_T11_04_anims.blend t12_01_preparer_export.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
arm = bpy.data.objects["Armature_FauveObsidienne"]
arm.name = "Armature"
hi = bpy.data.objects.get("SK_FauveObsidienne_high")
if hi: bpy.data.objects.remove(hi, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("_") or o.type in ("CAMERA", "LIGHT")]:
    bpy.data.objects.remove(o, do_unlink=True)
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
acts = [a.name for a in bpy.data.actions if a.name.startswith("A_FauveObsidienne_")]
lo = bpy.data.objects["SK_FauveObsidienne"]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "objets": [(o.name, o.type) for o in bpy.data.objects],
    "os": [b.name for b in arm.data.bones], "os_deform": [b.name for b in arm.data.bones if b.use_deform],
    "actions": acts, "materiaux": [m.name for m in lo.data.materials],
    "dimensions": [round(d, 3) for d in lo.dimensions]}))
