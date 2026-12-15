# T10 etape 7 -- queue en pompon touffu (reference Nico : petite boule de poils a l'arriere, mi-hauteur basse)
#   TRELLIS.2 l'avait generee en tige fine (retiree en t10_02/t10_06) : on la remodele.
#   High : coeur bruite + ~200 touffes couchees, fusionnees (remaillage voxel), lissees, grain fin, joint a SK_Lapyn_high (source du bake).
#   Low  : sphere simple ~500 tris, jointe a SK_Lapyn (piece separee -> un os de queue la pondere seule en T11).
#   Ensuite : t10_03 (UV) -> bake_maps -> t10_05 (materiau), puis mise a l'echelle finale.
# Usage : run_in_blender.py --blend SK_Lapyn_T10_06_final.blend t10_07_queue.py -- <blend_sortie> [rayon_m] [y] [z]
import bpy, bmesh, json, math, random, sys
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
RAYON = float(args[1]) if len(args) > 1 else 0.08
CENTRE = Vector((0.0, float(args[2]) if len(args) > 2 else 0.225, float(args[3]) if len(args) > 3 else 0.13))
FOURRURE = (0.0016, 0.0016, 0.0021, 1.0)   # lineaire, ~ sRGB (5,5,7) mediane de T_Lapyn_BC
RUGOSITE = 0.74


def deselect():
    for o in bpy.context.view_layer.objects:
        o.select_set(False)


def joindre(cible, piece):
    deselect()
    cible.hide_set(False)
    piece.select_set(True); cible.select_set(True)
    bpy.context.view_layer.objects.active = cible
    bpy.ops.object.join()


def retirer_moignon(ob):
    """Meme selection que t10_06 (arriere, au centre), trou ferme par holes_fill puis eventail."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    sel = [v for v in bm.verts if abs(v.co.x) < 0.05 and ((v.co.y > 0.19 and v.co.z < 0.075) or (v.co.y > 0.227 and v.co.z < 0.105))]
    bmesh.ops.delete(bm, geom=sel, context='VERTS')
    b = [e for e in bm.edges if e.is_boundary]
    if b:
        bmesh.ops.holes_fill(bm, edges=b, sides=300)
    restants = {e for e in bm.edges if e.is_boundary}
    while restants:
        e0 = restants.pop(); boucle = {e0}; pile = [e0]
        while pile:
            e = pile.pop()
            for v in e.verts:
                for e2 in v.link_edges:
                    if e2 in restants:
                        restants.discard(e2); boucle.add(e2); pile.append(e2)
        vs = {v for e in boucle for v in e.verts}
        c = bm.verts.new(sum((v.co for v in vs), Vector()) / len(vs))
        for e in boucle:
            for l in e.link_faces[0].loops:
                if l.edge == e:
                    try:
                        bm.faces.new((l.link_loop_next.vert, l.vert, c))
                    except ValueError:
                        pass
                    break
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    n = len(sel); bords = len([e for e in bm.edges if e.is_boundary])
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return n, bords


hi = bpy.data.objects["SK_Lapyn_high"]
moignon_high = retirer_moignon(hi)

# ---------- high ----------
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=RAYON * 0.85, location=CENTRE)
qh = bpy.context.active_object; qh.name = "Queue_high"
tex = bpy.data.textures.new("Touffes", 'CLOUDS'); tex.noise_scale = 0.03; tex.noise_depth = 2; tex.contrast = 1.5
m = qh.modifiers.new("Depl_touffes", 'DISPLACE'); m.texture = tex; m.strength = 0.02; m.mid_level = 0.5
bpy.ops.object.modifier_apply(modifier=m.name)
# touffes : ellipsoides etires vers l'exterieur et effiles au bout (effet boule de coton), repartition de Fibonacci
bm = bmesh.new(); bm.from_mesh(qh.data)
rng = random.Random(7)
N = 200
FLUX = Vector((0, 0.35, -0.45))                     # meches couchees vers l'arriere et le bas
for i in range(N):
    zf = 1 - 2 * (i + 0.5) / N; r = math.sqrt(1 - zf * zf); a = i * math.pi * (3 - math.sqrt(5))
    d = Vector((r * math.cos(a), r * math.sin(a), zf))
    d = (d + FLUX + Vector((rng.uniform(-.25, .25), rng.uniform(-.25, .25), rng.uniform(-.25, .25)))).normalized()
    longueur = RAYON * rng.uniform(0.22, 0.34); largeur = RAYON * rng.uniform(0.18, 0.25)
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Identity(4))
    for v in res["verts"]:
        t = (v.co.z + 1) / 2                         # 0 a la base, 1 au bout
        effile = 1.0 - 0.55 * t * t                  # bout plus fin
        v.co = Vector((v.co.x * largeur * effile, v.co.y * largeur * effile, v.co.z * longueur))
    rot = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    pos = Matrix.Translation(((d - FLUX * 0.5).normalized()) * (RAYON * 0.8))   # coordonnees locales (origine = CENTRE)
    bmesh.ops.transform(bm, matrix=pos @ rot, verts=res["verts"])
bm.to_mesh(qh.data); bm.free(); qh.data.update()
# fusion en une masse (remaillage voxel), lissage, puis grain fin de poils
m = qh.modifiers.new("Fusion", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.0025
m = qh.modifiers.new("Lisse", 'SMOOTH'); m.factor = 0.6; m.iterations = 4
tex_g = bpy.data.textures.new("Grain", 'CLOUDS'); tex_g.noise_scale = 0.006; tex_g.noise_depth = 1
m = qh.modifiers.new("Grain", 'DISPLACE'); m.texture = tex_g; m.strength = 0.003; m.mid_level = 0.5
for m in list(qh.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
qh.scale = (1.0, 0.92, 0.95)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
for p in qh.data.polygons:
    p.use_smooth = True
mat = bpy.data.materials.new("M_Lapyn_Queue_high"); mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs["Base Color"].default_value = FOURRURE
bsdf.inputs["Roughness"].default_value = RUGOSITE
bsdf.inputs["Metallic"].default_value = 0.0
qh.data.materials.append(mat)
tris_high = sum(len(p.vertices) - 2 for p in qh.data.polygons)
joindre(hi, qh)

# ---------- low ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=RAYON * 1.12, location=CENTRE)
ql = bpy.context.active_object; ql.name = "Queue_low"
ql.scale = (1.0, 0.92, 0.95)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
for p in ql.data.polygons:
    p.use_smooth = True
lo = bpy.data.objects["SK_Lapyn"]
ql.data.materials.append(lo.data.materials[0])
tris_low = len(ql.data.polygons)
joindre(lo, ql)

# le high reste visible : bake_maps le lit ensuite (t10_05 le masque)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "queue_tris_high": tris_high, "queue_tris_low": tris_low,
                               "low_tris_total": len(lo.data.polygons), "high_tris_total": len(hi.data.polygons),
                               "centre": list(CENTRE), "rayon": RAYON,
                               "moignon_high_sommets": moignon_high[0], "high_bords_restants": moignon_high[1]}))
