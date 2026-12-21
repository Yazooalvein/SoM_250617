# Prop_PilierIntact : export statique -- SK_Prop_PilierIntact renomme SM_Prop_PilierIntact, high et accessoires retires
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
hi = bpy.data.objects.get("SK_Prop_PilierIntact_high")
if hi: bpy.data.objects.remove(hi, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("_") or o.type in ("CAMERA", "LIGHT")]:
    bpy.data.objects.remove(o, do_unlink=True)
lo = bpy.data.objects["SK_Prop_PilierIntact"]; lo.name = lo.data.name = "SM_Prop_PilierIntact"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "dims": [round(d, 3) for d in lo.dimensions], "tris": len(lo.data.polygons)}))
