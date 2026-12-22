# Vasque au meme niveau que la fontaine sacree (0,96 -> 0,87 m) pour la transition ; sol et sommet inchanges. Idempotent.
import bpy, json
ob = bpy.data.objects["SM_Prop_FontaineCorrompue"]
if not ob.get("recale"):
    a, b = 0.96, 0.87
    top = max(v.co.z for v in ob.data.vertices)
    for v in ob.data.vertices:
        z = v.co.z
        v.co.z = z * b / a if z <= a else b + (z - a) * (top - b) / (top - a)
    ob["recale"] = True
    bpy.ops.wm.save_mainfile()
print("@@JSON@@" + json.dumps({"ok": True, "h": round(ob.dimensions.z, 3)}))
