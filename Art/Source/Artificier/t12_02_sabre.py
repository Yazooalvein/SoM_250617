# Soude le sabre a la main droite (os arm_lo_r, poids 1) dans le .blend d'export.
import bpy, bmesh, json, math, sys
from mathutils import Matrix, Vector
src = "C:/AI/Blender/Arme_SabreArtificier/SK_Arme_SabreArtificier_T12_export.blend"
with bpy.data.libraries.load(src) as (a, b): b.objects = ["SM_Arme_SabreArtificier"]
s = b.objects[0]; bpy.context.scene.collection.objects.link(s)
lo = bpy.data.objects["SK_Artificier"]; arm = bpy.data.objects["Armature"]
g = lo.vertex_groups["arm_lo_r"].index
coude = arm.data.bones["arm_lo_r"].head_local
main = [v.co for v in lo.data.vertices if any(x.group == g and x.weight > .7 for x in v.groups)]
main.sort(key=lambda c: (c - coude).length, reverse=True); main = main[:max(10, len(main) // 5)]
p = sum(main, Vector()) / len(main)
s.data.transform(s.matrix_world); s.matrix_world = Matrix.Identity(4)
s.data.transform(Matrix.Translation(p) @ Matrix.Rotation(math.radians(48), 4, "X") @ Matrix.Scale(.85, 4) @ Matrix.Translation((0, 0, -.14)))
s.vertex_groups.clear(); s.vertex_groups.new(name="arm_lo_r").add(range(len(s.data.vertices)), 1.0, "REPLACE")
for d in (lo, s):
    for i, uv in enumerate(d.data.uv_layers): uv.name = "UVMap" if i == 0 else uv.name
for o in bpy.context.selected_objects: o.select_set(False)
s.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
bpy.ops.object.join()
bpy.ops.wm.save_mainfile()
print("@@JSON@@" + json.dumps({"ok": True, "main": [round(c, 2) for c in p], "slots": [m.name for m in lo.data.materials]}))
