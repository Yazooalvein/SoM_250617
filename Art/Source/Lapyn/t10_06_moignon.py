# T10 etape 6 -- suppression du moignon restant de l'appendice sur le low SK_Lapyn (coordonnees finales, 0,6 m)
#   Boites (arriere, au centre, |x| < 0.05) : base y > 0.19 et z < 0.075 ; tige y > 0.227 et z < 0.105
#   (le corps s'arrete vers y = 0.225 a ces hauteurs). Trou rebouche, normales recalculees.
# Usage : run_in_blender.py --blend SK_Lapyn_T10_05_final.blend t10_06_moignon.py -- <blend_sortie>
import bpy, bmesh, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Lapyn"]
bm = bmesh.new(); bm.from_mesh(lo.data)
sel = [v for v in bm.verts if abs(v.co.x) < 0.05 and ((v.co.y > 0.19 and v.co.z < 0.075) or (v.co.y > 0.227 and v.co.z < 0.105))]
n = len(sel)
bmesh.ops.delete(bm, geom=sel, context='VERTS')
bords = [e for e in bm.edges if e.is_boundary]
nb = len(bords)
uv = bm.loops.layers.uv.active
anciennes = set(bm.faces)
if bords:
    bmesh.ops.holes_fill(bm, edges=bords, sides=100)
# repli : contours que holes_fill n'a pas fermes (contour irregulier) -> eventail autour d'un sommet central
restants = {e for e in bm.edges if e.is_boundary}
while restants:
    e0 = restants.pop()
    boucle = {e0}; pile = [e0]
    while pile:                                   # composante connexe d'aretes de bord
        e = pile.pop()
        for v in e.verts:
            for e2 in v.link_edges:
                if e2 in restants:
                    restants.discard(e2); boucle.add(e2); pile.append(e2)
    vs = {v for e in boucle for v in e.verts}
    c = bm.verts.new(sum((v.co for v in vs), Vector()) / len(vs))
    for e in boucle:
        a, b = e.verts
        f_adj = e.link_faces[0]
        # meme sens d'enroulement que la face voisine (arete parcourue a l'envers)
        for l in f_adj.loops:
            if l.edge == e:
                a, b = (l.vert, l.link_loop_next.vert)
                break
        try:
            bm.faces.new((b, a, c))
        except ValueError:
            pass
# UV des faces de bouchage : petite projection plane (aire non nulle) centree sur l'UV d'un sommet voisin
# d'origine -> la face echantillonne la fourrure juste a cote, sans UV degeneres ni recouvrement notable
TAILLE_UV = 0.004
nouvelles = [f for f in bm.faces if f not in anciennes]
bmesh.ops.triangulate(bm, faces=nouvelles)
for f in [f for f in bm.faces if f not in anciennes]:
    centre = None
    for l in f.loops:
        for lf in l.vert.link_loops:
            if lf.face in anciennes:
                centre = lf[uv].uv.copy()
                break
        if centre:
            break
    nrm = f.normal if f.normal.length > 0 else Vector((0, 0, 1))
    t = nrm.orthogonal().normalized(); b = nrm.cross(t).normalized()
    c3 = f.calc_center_median()
    pts = [Vector(((l.vert.co - c3).dot(t), (l.vert.co - c3).dot(b))) for l in f.loops]
    r = max(p.length for p in pts) or 1.0
    for l, p in zip(f.loops, pts):
        l[uv].uv = (centre or Vector((0.5, 0.5))) + p * (TAILLE_UV / r)


# faces UV d'aire nulle heritees du depliage (faces quasi plates dans la copie lissee) :
# meme mini-projection, centree sur leur propre UV moyen
def aire_uv(f):
    p = [l[uv].uv for l in f.loops]
    return abs(sum(p[i].x * p[i - 1].y - p[i - 1].x * p[i].y for i in range(len(p)))) / 2


uv_nulles = [f for f in bm.faces if aire_uv(f) < 1e-10]
for f in uv_nulles:
    centre = sum((l[uv].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    nrm = f.normal if f.normal.length > 0 else Vector((0, 0, 1))
    t = nrm.orthogonal().normalized(); b = nrm.cross(t).normalized()
    c3 = f.calc_center_median()
    pts = [Vector(((l.vert.co - c3).dot(t), (l.vert.co - c3).dot(b))) for l in f.loops]
    r = max(p.length for p in pts)
    if r < 1e-9:   # face degeneree aussi en 3D : petit triangle UV arbitraire
        pts = [Vector((1, 0)), Vector((-0.5, 0.87)), Vector((-0.5, -0.87))][:len(f.loops)]; r = 1.0
    for l, p in zip(f.loops, pts):
        l[uv].uv = centre + p * (0.0005 / r)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    f.smooth = True
res = {"sommets_supprimes": n, "bords_bouches": nb, "faces_uv_nulles_corrigees": len(uv_nulles),
       "bords_restants": len([e for e in bm.edges if e.is_boundary]),
       "non_manifold": len([e for e in bm.edges if len(e.link_faces) > 2])}
bm.to_mesh(lo.data); bm.free(); lo.data.update()
res["tris"] = len(lo.data.polygons)
co = [v.co for v in lo.data.vertices]
res["min"] = [round(min(c[i] for c in co), 4) for i in range(3)]
res["max"] = [round(max(c[i] for c in co), 4) for i in range(3)]
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, **res}))
