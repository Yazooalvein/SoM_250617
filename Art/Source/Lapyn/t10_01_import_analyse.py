# T10 etape 1 -- import du .glb TRELLIS.2 de Lapyn + analyse (parties connexes, materiau, textures)
# Usage : run_in_blender.py --empty t10_01_import_analyse.py -- <glb> <blend_sortie>
import bpy, bmesh, json, sys
from mathutils import Vector

glb, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.import_scene.gltf(filepath=glb)
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
ob.name = ob.data.name = "SK_Lapyn"
bpy.ops.wm.save_as_mainfile(filepath=out)

mw = ob.matrix_world
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
seen, parts = set(), []
for v in bm.verts:
    if v.index in seen:
        continue
    stack, comp = [v], []
    seen.add(v.index)
    while stack:
        x = stack.pop(); comp.append(x)
        for e in x.link_edges:
            o = e.other_vert(x)
            if o.index not in seen:
                seen.add(o.index); stack.append(o)
    co = [mw @ c.co for c in comp]
    mn = [round(min(c[i] for c in co), 3) for i in range(3)]
    mx = [round(max(c[i] for c in co), 3) for i in range(3)]
    parts.append({"verts": len(comp), "min": mn, "max": mx})
parts.sort(key=lambda p: -p["verts"])

mats = []
for m in ob.data.materials:
    nodes = [(n.type, n.image.name if getattr(n, "image", None) else "") for n in m.node_tree.nodes] if m.use_nodes else []
    mats.append({"name": m.name, "nodes": nodes})
imgs = [{"name": i.name, "size": list(i.size), "colorspace": i.colorspace_settings.name} for i in bpy.data.images]

print("@@JSON@@" + json.dumps({"ok": True, "object": ob.name, "faces": len(ob.data.polygons),
                               "dims": [round(d, 3) for d in ob.dimensions], "loc": list(ob.location),
                               "rot": list(ob.rotation_euler), "scale": list(ob.scale),
                               "parts": parts[:10], "n_parts": len(parts), "materials": mats, "images": imgs}))
