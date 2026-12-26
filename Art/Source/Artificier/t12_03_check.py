import bpy, json
lo = bpy.data.objects["SK_Artificier"]
print("@@JSON@@" + json.dumps({"tris": len(lo.data.polygons), "slots": [m.name for m in lo.data.materials], "uv": [u.name for u in lo.data.uv_layers]}))
