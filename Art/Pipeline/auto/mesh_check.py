# Controle automatique d'un .glb TRELLIS (boucle de generation) : mesures + 4 rendus.
# Usage : run_in_blender.py --empty mesh_check.py -- <glb> <dossier_rendus> <tag>
# Sortie (@@JSON@@) : dims, ratios, nb de contacts au sol (pattes), pieces detachees, chemins des rendus.
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

glb, rdir, tag = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(rdir, exist_ok=True)
bpy.ops.import_scene.gltf(filepath=glb)
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
mw = ob.matrix_world
bm = bmesh.new(); bm.from_mesh(ob.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table()
P = [mw @ v.co for v in bm.verts]
mn = Vector([min(p[i] for p in P) for i in range(3)]); mx = Vector([max(p[i] for p in P) for i in range(3)])
d = mx - mn; H = d.z
# pieces connexes
seen, parts = set(), []
for v in bm.verts:
    if v.index in seen: continue
    st, comp = [v], 0; seen.add(v.index)
    while st:
        x = st.pop(); comp += 1
        for e in x.link_edges:
            o = e.other_vert(x)
            if o.index not in seen: seen.add(o.index); st.append(o)
    parts.append(comp)
parts.sort(reverse=True)
tot = len(P)
big = [p for p in parts if p >= 0.01 * tot]
# contacts au sol : sommets sous 5 % de la hauteur, regroupes par cases de 6 % de la hauteur (voisinage 8)
cell = 0.06 * H
cells = {}
for p in P:
    if p.z < mn.z + 0.05 * H:
        k = (int((p.x - mn.x) / cell), int((p.y - mn.y) / cell)); cells[k] = cells.get(k, 0) + 1
cells = {k: n for k, n in cells.items() if n >= 8}
lab, nclu = {}, 0
for k in cells:
    if k in lab: continue
    nclu += 1; st = [k]; lab[k] = nclu
    while st:
        a = st.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                b = (a[0] + dx, a[1] + dy)
                if b in cells and b not in lab: lab[b] = nclu; st.append(b)
# rendus
ctr = (mn + mx) / 2; size = max(d)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 512
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.75, 0.75, 0.77, 1)
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 2.5
sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.1
sc.collection.objects.link(cam); sc.camera = cam
rend = []
for name, v in {"face": (0, -1, 0), "profil": (1, 0, 0), "dos": (0, 1, 0), "trois_quarts": (0.7, -0.7, 0.2)}.items():
    v = Vector(v).normalized(); cam.location = ctr + v * size * 3
    cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"{tag}_{name}.png"); bpy.ops.render.render(write_still=True); rend.append(sc.render.filepath)
print("@@JSON@@" + json.dumps({"ok": True, "dims": [round(x, 3) for x in d], "w_over_h": round(d.x / H, 3), "d_over_h": round(d.y / H, 3),
      "contacts": nclu, "parts_big": len(big), "parts_total": len(parts), "main_share": round(parts[0] / tot, 3), "rendus": rend}))
