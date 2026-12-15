# Hero T01 -- import du .glb TRELLIS.2 + analyse (parties connexes, dimensions) + rendus face/dos/profil/3-4
# Usage : run_in_blender.py --empty t01_01_import_rendus.py -- <glb> <blend_sortie> <dossier_rendus>
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

glb, out, rdir = sys.argv[sys.argv.index("--") + 1:][:3]
tag = os.path.splitext(os.path.basename(glb))[0]
os.makedirs(rdir, exist_ok=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
ob = meshes[0]
ob.name = ob.data.name = "SK_Hero"

# --- analyse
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
    parts.append({"verts": len(comp),
                  "min": [round(min(c[i] for c in co), 3) for i in range(3)],
                  "max": [round(max(c[i] for c in co), 3) for i in range(3)]})
parts.sort(key=lambda p: -p["verts"])
imgs = [{"name": i.name, "size": list(i.size)} for i in bpy.data.images]
bpy.ops.wm.save_as_mainfile(filepath=out)

# --- rendus
bb = [mw @ Vector(c) for c in ob.bound_box]
mn = Vector([min(c[i] for c in bb) for i in range(3)]); mx = Vector([max(c[i] for c in bb) for i in range(3)])
ctr = (mn + mx) / 2; size = max(mx - mn)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = sc.render.resolution_y = 1024
sc.render.film_transparent = False
w = sc.world or bpy.data.worlds.new("W"); sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (0.75, 0.75, 0.77, 1); bgn.inputs[1].default_value = 1.0
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.1
sc.collection.objects.link(cam); sc.camera = cam
views = {"face": (0, -1, 0), "dos": (0, 1, 0), "profil": (1, 0, 0), "trois_quarts": (0.7, -0.7, 0.15)}
rendus = []
for name, d in views.items():
    d = Vector(d).normalized()
    cam.location = ctr + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"{tag}_{name}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

# gros plan tete (haut du mesh)
cam.data.ortho_scale = size * 0.22
for name, d in {"tete_face": (0, -1, 0), "tete_trois_quarts": (0.7, -0.7, 0.1)}.items():
    d = Vector(d).normalized()
    cam.location = Vector((ctr.x, ctr.y, mx.z - size * 0.09)) + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"{tag}_{name}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

print("@@JSON@@" + json.dumps({"ok": True, "faces": len(ob.data.polygons), "verts": len(ob.data.vertices),
                               "dims": [round(d, 3) for d in ob.dimensions], "n_parts": len(parts),
                               "parts": parts[:8], "images": imgs, "rendus": rendus}))
