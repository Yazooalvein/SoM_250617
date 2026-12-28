# Fee : export statique -- SK_Fee renomme SM_Fee, high et accessoires retires
import bpy, json, sys
out = sys.argv[sys.argv.index("--") + 1]
hi = bpy.data.objects.get("SK_Fee_high")
if hi: bpy.data.objects.remove(hi, do_unlink=True)
for o in [o for o in bpy.data.objects if o.name.startswith("_") or o.type in ("CAMERA", "LIGHT")]:
    bpy.data.objects.remove(o, do_unlink=True)
lo = bpy.data.objects["SK_Fee"]; lo.name = lo.data.name = "SM_Fee"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "dims": [round(d, 3) for d in lo.dimensions], "tris": len(lo.data.polygons)}))
