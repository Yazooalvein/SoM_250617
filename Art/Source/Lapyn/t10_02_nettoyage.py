# T10 etape 2 -- nettoyage Lapyn : prepare la paire high (source du bake) / low (mob en jeu)
#   high : soudure des coutures glTF, suppression de l'appendice, trous bouches, topologie corrigee,
#          echelle + origine au sol au centre ; garde UV et textures TRELLIS.2
#   low  : copie decimee au budget, UV redeplies sans recouvrement, materiau M_Lapyn vide (rempli par le bake)
# Usage : run_in_blender.py --blend SK_Lapyn_T10_01_import.blend t10_02_nettoyage.py -- <blend_sortie> [hauteur_m] [tris_cible]
import bpy, bmesh, json, sys
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
HAUTEUR = float(args[1]) if len(args) > 1 else 0.6      # hauteur finale oreilles comprises (provisoire)
TRIS = int(args[2]) if len(args) > 2 else 8000          # budget mob 5 000 - 10 000
rapport = {}


def composantes(bm):
    bm.verts.ensure_lookup_table()
    seen, comps = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, c = [v], []
        seen.add(v.index)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen:
                    seen.add(o.index); st.append(o)
        comps.append(c)
    return sorted(comps, key=len, reverse=True)


def reparer(bm, passes=4):
    """Bouche les trous, supprime les aretes non-manifold, recalcule les normales."""
    for _ in range(passes):
        nm = [e for e in bm.edges if len(e.link_faces) > 2]
        if nm:
            faces = {f for e in nm for f in e.link_faces}
            bmesh.ops.delete(bm, geom=list(faces), context='FACES')
        bords = [e for e in bm.edges if e.is_boundary]
        if bords:
            bmesh.ops.holes_fill(bm, edges=bords, sides=300)
        perdus = [v for v in bm.verts if not v.link_faces]
        if perdus:
            bmesh.ops.delete(bm, geom=perdus, context='VERTS')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if not [e for e in bm.edges if len(e.link_faces) != 2]:
            break
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    return {"bords": len([e for e in bm.edges if e.is_boundary]),
            "non_manifold": len([e for e in bm.edges if len(e.link_faces) > 2])}


# ---------- HIGH ----------
hi = bpy.data.objects["SK_Lapyn"]
hi.name = "SK_Lapyn_high"; hi.data.name = "SK_Lapyn_high"
bm = bmesh.new(); bm.from_mesh(hi.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
app = [v for v in bm.verts if v.co.y > 0.15 and v.co.z < -0.2]      # tige fine arriere-bas, hors tete
rapport["sommets_appendice_supprimes"] = len(app)
bmesh.ops.delete(bm, geom=app, context='VERTS')
comps = composantes(bm)
if len(comps) > 1:
    bmesh.ops.delete(bm, geom=[v for c in comps[1:] for v in c], context='VERTS')
rapport["morceaux_detaches_supprimes"] = len(comps) - 1
rapport["high_topologie"] = reparer(bm)
bm.to_mesh(hi.data); bm.free(); hi.data.update()

# echelle + origine au sol au centre (appliquees aux donnees)
co = [hi.matrix_world @ v.co for v in hi.data.vertices]
mn = Vector([min(c[i] for c in co) for i in range(3)]); mx = Vector([max(c[i] for c in co) for i in range(3)])
k = HAUTEUR / (mx.z - mn.z)
centre = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
hi.data.transform(hi.matrix_world)
hi.matrix_world = Matrix.Identity(4)
hi.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-centre))
hi.data.update()
for p in hi.data.polygons:
    p.use_smooth = True
rapport["high_tris"] = len(hi.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=out.replace(".blend", "_a_high.blend"), copy=True)

# ---------- LOW ----------
lo = hi.copy(); lo.data = hi.data.copy()
lo.name = "SK_Lapyn"; lo.data.name = "SK_Lapyn"
bpy.context.scene.collection.objects.link(lo)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = lo
lo.select_set(True)
mod = lo.modifiers.new("Decimate", 'DECIMATE')
mod.decimate_type = 'COLLAPSE'
mod.ratio = min(1.0, TRIS / len(lo.data.polygons))
mod.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=mod.name)
bm = bmesh.new(); bm.from_mesh(lo.data)
reparer(bm)
# petits bords residuels de la decimation (aretes < 1,5 cm) : souder leurs sommets proches puis reboucher
bv = list({v for e in bm.edges if e.is_boundary for v in e.verts})
if bv:
    bmesh.ops.remove_doubles(bm, verts=bv, dist=0.004)
    b = [e for e in bm.edges if e.is_boundary]
    if b:
        bmesh.ops.holes_fill(bm, edges=b, sides=50)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
rapport["low_topologie"] = {"bords": len([e for e in bm.edges if e.is_boundary]),
                            "non_manifold": len([e for e in bm.edges if len(e.link_faces) > 2])}
bm.to_mesh(lo.data); bm.free(); lo.data.update()
for p in lo.data.polygons:
    p.use_smooth = True
rapport["low_tris"] = len(lo.data.polygons)

# UV neufs, sans recouvrement
while lo.data.uv_layers:
    lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.01, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

# materiau cible du bake
mat = bpy.data.materials.new("M_Lapyn"); mat.use_nodes = True
lo.data.materials.clear(); lo.data.materials.append(mat)

co = [v.co for v in lo.data.vertices]
rapport["low_min"] = [round(min(c[i] for c in co), 4) for i in range(3)]
rapport["low_max"] = [round(max(c[i] for c in co), 4) for i in range(3)]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, **rapport}))
