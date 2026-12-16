# Hache1H T06 -- prepare l'export : pivot a la poignee (centre du cuir), pas au sol
#   Exception a la convention "origine au sol" : une arme s'attache par son pivot au socket HandGrip_R du heros.
#   Le z du centre du cuir est mesure sur le mesh (bande de sommets la plus sombre en bas du manche) ou passe en argument.
#   Manche le long de +Z, lame dans le plan XZ. Orientation finale a caler dans UE sur celle de l'epee (BP_Weapon_Sword).
# Usage : run_in_blender.py --blend SM_Hache1H_T05_final.blend t06_preparer_export.py -- <blend_sortie> [z_poignee_m]
import bpy, json, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; zg = float(a[1]) if len(a) > 1 else 0.16
for o in [o for o in bpy.data.objects if o.name != "SM_Hache1H"]:
    bpy.data.objects.remove(o, do_unlink=True)
ob = bpy.data.objects["SM_Hache1H"]
ob.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -zg)))
ob.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=out)
zs = [v.co.z for v in ob.data.vertices]
print("@@JSON@@" + json.dumps({"ok": True, "z_poignee": zg, "z_min": round(min(zs), 3), "z_max": round(max(zs), 3),
      "tris": sum(len(p.vertices) - 2 for p in ob.data.polygons), "materiaux": [m.name for m in ob.data.materials]}))
