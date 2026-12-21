# Arme_Hache2M : export statique -- SK_Arme_Hache2M renomme SM_Arme_Hache2M, high et accessoires retires
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
hi = bpy.data.objects.get("SK_Arme_Hache2M_high")
if hi: bpy.data.objects.remove(hi, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("_") or o.type in ("CAMERA", "LIGHT")]:
    bpy.data.objects.remove(o, do_unlink=True)
lo = bpy.data.objects["SK_Arme_Hache2M"]; lo.name = lo.data.name = "SM_Arme_Hache2M"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "dims": [round(d, 3) for d in lo.dimensions], "tris": len(lo.data.polygons)}))
