# Prop_FontaineCorrompue T02 etape 3 -- redepliage UV du low SK_Prop_FontaineCorrompue en grands ilots (avant bake)
# Les UV sont calcules sur une copie lissee (meme topologie), puis recopies sur le low :
# le relief bossele de la fourrure ne fragmente plus le depliage ; il revient par la normal map au bake.
# Usage : run_in_blender.py --blend SK_Prop_FontaineCorrompue_T10_02_clean.blend t10_03_uv.py -- <blend_sortie> [angle_deg] [iterations_lissage]
import bpy, bmesh, json, math, sys

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
angle = float(args[1]) if len(args) > 1 else 66.0
iters = int(args[2]) if len(args) > 2 else 30

lo = bpy.data.objects["SK_Prop_FontaineCorrompue"]

# copie lissee
tmp = lo.copy(); tmp.data = lo.data.copy(); tmp.name = "TMP_uv_lisse"
bpy.context.scene.collection.objects.link(tmp)
m = tmp.modifiers.new("Lisse", 'SMOOTH'); m.factor = 0.8; m.iterations = iters
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = tmp
tmp.select_set(True)
bpy.ops.object.modifier_apply(modifier=m.name)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.004, area_weight=0.0,
                         correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

# recopie des UV coin par coin (topologie identique)
src = tmp.data.uv_layers.active.data
dst = lo.data.uv_layers.active.data
assert len(src) == len(dst)
for i in range(len(src)):
    dst[i].uv = src[i].uv
bpy.data.objects.remove(tmp, do_unlink=True)


def ilots_uv(mesh):
    """Deux faces voisines sont dans le meme ilot si leurs UV coincident sur l'arete commune."""
    bm = bmesh.new(); bm.from_mesh(mesh)
    uv = bm.loops.layers.uv.active
    bm.faces.ensure_lookup_table()

    def uv_de(face, vert):
        for l in face.loops:
            if l.vert == vert:
                return l[uv].uv
    seen, n = set(), 0
    for f in bm.faces:
        if f.index in seen:
            continue
        n += 1
        st = [f]; seen.add(f.index)
        while st:
            x = st.pop()
            for e in x.edges:
                for g in e.link_faces:
                    if g.index in seen:
                        continue
                    if all((uv_de(x, v) - uv_de(g, v)).length < 1e-5 for v in e.verts):
                        seen.add(g.index); st.append(g)
    bm.free()
    return n


def corriger_uv_nulles(mesh):
    """Faces UV d'aire nulle (faces quasi plates dans la copie lissee) : mini-projection plane sur leur UV moyen."""
    from mathutils import Vector
    bm = bmesh.new(); bm.from_mesh(mesh); uv = bm.loops.layers.uv.active

    def aire(f):
        p = [l[uv].uv for l in f.loops]
        return abs(sum(p[i].x * p[i - 1].y - p[i - 1].x * p[i].y for i in range(len(p)))) / 2
    nulles = [f for f in bm.faces if aire(f) < 1e-10]
    for f in nulles:
        centre = sum((l[uv].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
        nrm = f.normal if f.normal.length > 0 else Vector((0, 0, 1))
        t = nrm.orthogonal().normalized(); b = nrm.cross(t).normalized()
        c3 = f.calc_center_median()
        pts = [Vector(((l.vert.co - c3).dot(t), (l.vert.co - c3).dot(b))) for l in f.loops]
        r = max(p.length for p in pts)
        if r < 1e-9:
            pts = [Vector((1, 0)), Vector((-0.5, 0.87)), Vector((-0.5, -0.87))][:len(f.loops)]; r = 1.0
        for l, p in zip(f.loops, pts):
            l[uv].uv = centre + p * (0.0005 / r)
    bm.to_mesh(mesh); bm.free()
    return len(nulles)


nulles = corriger_uv_nulles(lo.data)
n = ilots_uv(lo.data)

# avant re-bake : retirer les anciennes textures du .blend (sinon le bake ecrit T_Prop_FontaineCorrompue_BC.001...)
# et remettre M_Prop_FontaineCorrompue a vide ; t10_05 le recable apres le bake
anciennes = [i.name for i in bpy.data.images if i.name.startswith("T_Prop_FontaineCorrompue")]
for nom in anciennes:
    bpy.data.images.remove(bpy.data.images[nom])
mat = bpy.data.materials.get("M_Prop_FontaineCorrompue")
if mat and mat.use_nodes:
    nt = mat.node_tree
    for nd in [nd for nd in nt.nodes if nd.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')]:
        nt.nodes.remove(nd)

bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "angle_deg": angle, "lissage_iterations": iters, "ilots_uv": n,
                               "faces_uv_nulles_corrigees": nulles, "images_retirees": anciennes}))
