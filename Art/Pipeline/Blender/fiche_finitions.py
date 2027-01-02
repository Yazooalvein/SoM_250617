# Finitions : col, doublure de veste, gants et poignets, cicatrice.
# blender -b v3/final/Hero_tenue.blend -P fiche_finitions.py -- sortie_dir
import bpy, bmesh, sys, math, os, mathutils
import numpy as np
V = mathutils.Vector
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; ob = bpy.data.objects
arm = ob['Armature']; corps = ob['SK_Hero']; veste = ob['Veste']; chemise = ob['Chemise']; tenue = ob['Tenue']


def matiere(nom, rvb, rug):
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.diffuse_color = (*rvb, 1)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rvb, 1); b.inputs['Roughness'].default_value = rug
    return m


def poids_de(objs):
    pts = []
    for o in objs:
        noms = [g.name for g in o.vertex_groups]
        pts += [(v.co.copy(), {noms[g.group]: g.weight for g in v.groups}) for v in o.data.vertices]
    t = mathutils.kdtree.KDTree(len(pts))
    for i, (c, _) in enumerate(pts):
        t.insert(c, i)
    t.balance()
    return lambda p: pts[t.find(p)[1]][1]


def tube(nom, anneaux, M, mat, poids, ep=0.004):
    sommets = [p for a in anneaux for p in a]
    faces = [(M * i + j, M * i + (j + 1) % M, M * (i + 1) + (j + 1) % M, M * (i + 1) + j) for i in range(len(anneaux) - 1) for j in range(M)]
    me = bpy.data.meshes.new(nom); me.from_pydata(sommets, [], faces); me.update()
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); me.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = ep; md.offset = 0
    bpy.ops.object.modifier_apply(modifier=md.name)
    for p in o.data.polygons:
        p.use_smooth = True
    for v in o.data.vertices:
        for n, w in poids(v.co).items():
            if w > 0:
                (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
    o.modifiers.new('a', 'ARMATURE').object = arm; o.parent = arm
    return o


def couper(o, co, no, garder=None, effacer=None):
    bm = bmesh.new(); bm.from_mesh(o.data)
    geo = [f for f in bm.faces if garder is None or garder(f.calc_center_median())]
    es = list({e for f in geo for e in f.edges}); vs = list({v for f in geo for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=vs + es + geo, plane_co=co, plane_no=no)
    if effacer:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if effacer(f.calc_center_median())], context='FACES')
    bm.to_mesh(o.data); bm.free(); o.data.update()


toile = bpy.data.materials['toile']
cuir = matiere('cuir_doublure', (0.018, 0.011, 0.010), 0.6)
cuir_poignet = matiere('cuir_poignet', (0.035, 0.018, 0.014), 0.5)
pc = poids_de([corps])


def doux_(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- 1. col roule propre
peau_i = 0
couper(chemise, (0, 0, 1.47), (0, 0, 1), effacer=lambda c: c.z > 1.47 or (c.z > 1.43 and abs(c.x) > 0.07))
i_cuir = len(corps.data.materials); corps.data.materials.append(cuir)
for p in corps.data.polygons:
    m = corps.data.materials[p.material_index]
    if m and m.name == 'toile':
        if (abs(p.center.x) > 0.062 or p.center.y > 0.02) and p.center.z < 1.53:
            p.material_index = i_cuir
        elif p.center.z > 1.535:
            p.material_index = peau_i
cou = [v.co for v in corps.data.vertices if abs(v.co.x) < 0.075 and 1.48 < v.co.z < 1.57]
M = 64
anneaux = []
for z, marge in ((1.455, 0.016), (1.480, 0.012), (1.500, 0.009), (1.515, 0.012), (1.533, 0.008), (1.550, 0.012), (1.561, 0.010), (1.558, 0.003)):
    q = [p for p in cou if abs(p.z - max(z, 1.49)) < 0.014]
    cy = (min(p.y for p in q) + max(p.y for p in q)) / 2
    rx = max(abs(p.x) for p in q); ry = (max(p.y for p in q) - min(p.y for p in q)) / 2
    rx, ry = min(rx, 0.060), min(ry, 0.066)
    an = []
    for j in range(M):
        th = 2 * math.pi * j / M
        f = 1 + 0.02 * math.sin(th * 5 + z * 300)
        devant = max(0.0, math.cos(th)) ** 6
        an.append(V(((rx + marge) * f * math.sin(th), cy - (ry + marge) * f * math.cos(th), min(z - (0.012 * devant if z > 1.5 else 0), 1.478 + 0.09 * doux_(math.cos(th) + 0.55)))))
    anneaux.append(an)
tube('Col', anneaux, M, toile, pc)

couper(chemise, (0, 0.01, 0), (0, 1, 0), garder=lambda c: c.z > 1.36, effacer=lambda c: c.z > 1.36 and c.y > 0.01)

# ---------------------------------------------------------------- 2. doublure : les trous de la veste montrent du cuir
d = veste.copy(); d.data = veste.data.copy(); d.name = 'Doublure'; sc.collection.objects.link(d)
for v in d.data.vertices:
    r_ = V((v.co.x, v.co.y - 0.012, 0))
    if r_.length > 1e-4:
        v.co -= r_.normalized() * 0.014
bm = bmesh.new(); bm.from_mesh(d.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > 0.15 or f.calc_center_median().z > 1.45 or f.calc_center_median().y < -0.02], context='FACES'); bm.to_mesh(d.data); bm.free()
d.data.materials.clear(); d.data.materials.append(cuir)
for p in d.data.polygons:
    p.material_index = 0

# faces pales du dos de la veste (nuque, eclats) : cuir
tv = next(n for n in veste.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)).image
Wv, Hv = tv.size; qv = np.empty(Wv * Hv * 4, dtype=np.float32); tv.pixels.foreach_get(qv); qv = qv.reshape(Hv, Wv, 4)
uvv = veste.data.uv_layers.active.data
i_v = len(veste.data.materials); veste.data.materials.append(cuir); n_pale = 0
for p in veste.data.polygons:
    if p.center.y < 0.02:
        continue
    us = [uvv[l].uv for l in p.loop_indices]
    mi = sum(us, mathutils.Vector((0, 0))) / len(us)
    for u in [mi] + [(u + mi) / 2 for u in us]:
        c = qv[int(u.y % 1 * Hv), int(u.x % 1 * Wv), :3]; mx = float(c.max())
        if mx > 0.28 and mx - float(c.min()) < 0.38 * mx:
            p.material_index = i_v; n_pale += 1; break
print('PALES', n_pale)

# ---------------------------------------------------------------- 3. gants nets et poignets
for s in (1, -1):
    couper(corps, (s * 0.755, 0, 0), (1, 0, 0), garder=lambda c: s * c.x > 0.70 and c.z > 1.2)
ig = next(i for i, m in enumerate(corps.data.materials) if m.name == 'gant')
for p in corps.data.polygons:
    if p.center.z > 1.2 and abs(p.center.x) > 0.645:
        p.material_index = ig if abs(p.center.x) < 0.755 else peau_i
for s in (1, -1):
    couper(tenue, (s * 0.652, 0, 0), (1, 0, 0), garder=lambda c: s * c.x > 0.6 and c.z > 1.2, effacer=lambda c: s * c.x > 0.652 and c.z > 1.2)
pt = poids_de([tenue, corps])
for s, sfx in ((1, 'l'), (-1, 'r')):
    bague = [v.co for o in (tenue, corps) for v in o.data.vertices if abs(v.co.x - s * 0.648) < 0.012 and v.co.z > 1.2]
    M = 40
    anneaux = []
    for x, k in ((0.612, 1.02), (0.620, 1.10), (0.632, 1.06), (0.660, 1.06), (0.678, 1.12), (0.690, 0.96)):
        cy = (min(p.y for p in bague) + max(p.y for p in bague)) / 2; cz = (min(p.z for p in bague) + max(p.z for p in bague)) / 2
        ry = (max(p.y for p in bague) - min(p.y for p in bague)) / 2; rz = (max(p.z for p in bague) - min(p.z for p in bague)) / 2
        ry, rz = min(ry, 0.045), min(rz, 0.043)
        anneaux.append([V((s * x, cy + (ry * k + 0.002) * math.cos(2 * math.pi * j / M), cz + (rz * k + 0.002) * math.sin(2 * math.pi * j / M))) for j in range(M)])
    tube('Poignet_' + sfx, anneaux, M, cuir_poignet, pt)

# ---------------------------------------------------------------- 5. cicatrice en X sur la joue gauche
mat = corps.data.materials[peau_i]
noeud = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
im = noeud.image.copy(); noeud.image = im
W, H = im.size; px = np.empty(W * H * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)
me = corps.data; me.calc_loop_triangles(); uv = me.uv_layers['UVMap'].data
pos = np.full((H, W, 2), np.nan, dtype=np.float32)
for t in me.loop_triangles:
    P = np.array([me.vertices[i].co[:] for i in t.vertices])
    c = P.mean(0)
    if not (1.46 < c[2] < 1.68 and abs(c[0]) < 0.09 and c[1] < 0.02) or t.material_index != peau_i:
        continue
    U = np.array([[uv[l].uv.x * W, uv[l].uv.y * H] for l in t.loops])
    x0, y0 = np.floor(U.min(0) - 1).astype(int); x1, y1 = np.ceil(U.max(0) + 1).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    A = np.array([U[1] - U[0], U[2] - U[0]]).T
    if abs(np.linalg.det(A)) < 1e-9:
        continue
    b = np.linalg.solve(A, np.stack([gx.ravel() - U[0, 0], gy.ravel() - U[0, 1]]))
    w = np.stack([1 - b[0] - b[1], b[0], b[1]])
    dedans = (w > -0.08).all(0)
    p3 = (w[:, dedans].T @ P)
    pos[gy.ravel()[dedans].astype(int), gx.ravel()[dedans].astype(int)] = p3[:, [0, 2]]
ok = ~np.isnan(pos[:, :, 0])
rgb = px[:, :, :3]


def boite(a, r):
    c = np.pad(a, ((r + 1, r), (r + 1, r)), mode='edge').cumsum(0, dtype=np.float64).cumsum(1)
    k = 2 * r + 1
    return ((c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)).astype(np.float32)


def gonfler(m, n):
    for _ in range(n):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def combler(marque, sain, nom):
    """Remplace les texels marques par la moyenne des texels sains alentour."""
    reste = marque.copy(); base = sain & ~marque
    for r in (6, 12, 24, 48):
        poids = boite(base.astype(np.float32), r)
        ici = reste & (poids > 0.08)
        for i in range(3):
            moy = boite(rgb[:, :, i] * base, r) / np.maximum(poids, 1e-6)
            rgb[:, :, i][ici] = moy[ici]
        reste &= ~ici
    print('TEXTURE', nom, int(marque.sum()), 'non comble', int(reste.sum()))


lum = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
gr = rgb[:, :, 1] / np.maximum(rgb[:, :, 0], 1e-3)
joue = np.zeros((H, W), bool)
for cx in (0.045, -0.047):
    joue |= ok & (((pos[:, :, 0] - cx) / 0.034) ** 2 + ((pos[:, :, 1] - 1.615) / 0.028) ** 2 < 1)
peau = ok & (lum > 0.45) & (rgb[:, :, 0] > rgb[:, :, 2] + 0.12)
n_ = np.maximum(boite(peau.astype(np.float32), 22), 1e-6)
lum_m = boite(lum * peau, 22) / n_; gr_m = boite(gr * peau, 22) / n_
trait = joue & ((gr < gr_m - 0.07) | (lum < lum_m - 0.07)) & (lum > 0.22)
combler(gonfler(trait, 3) & joue, peau & ~gonfler(trait, 3), 'joues')
cou_z = ok & (np.abs(pos[:, :, 0]) < 0.062) & (pos[:, :, 1] > 1.47) & (pos[:, :, 1] < 1.566)
tache = cou_z & ((lum < 0.42) | (rgb[:, :, 2] > rgb[:, :, 0] * 0.85))
combler(gonfler(tache, 4) & cou_z, ok & (lum > 0.45) & (rgb[:, :, 0] > rgb[:, :, 2] + 0.12), 'cou')
cx, cz, L = 0.044, 1.614, 0.014
for dx, dz in ((1, 1), (1, -1)):
    u = np.array([dx, dz]) / math.sqrt(2)
    rel = pos - np.array([cx, cz], dtype=np.float32)
    t = np.clip(rel @ u, -L, L)
    dist = np.linalg.norm(rel - t[:, :, None] * u, axis=2)
    larg = 0.0017 * (1 - 0.55 * np.abs(t) / L)
    a = np.where(ok, np.clip((larg - dist) / 0.0006 + 0.5, 0, 1), 0)
    a = np.nan_to_num(a)[:, :, None]
    rgb[:] = rgb * (1 - a) + np.array([0.52, 0.17, 0.13], dtype=np.float32) * a
px[:, :, :3] = rgb; im.pixels.foreach_set(px.ravel()); im.pack()
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_tenue.blend', copy=True)
print('FINI', out)
