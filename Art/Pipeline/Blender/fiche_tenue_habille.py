# Variante 2 de la tenue : le vetement entier est repris du modele habille (formes d'origine), poids copies du corps propre.
# Tete et mains = corps de base. blender -b rig_03b.blend -P fiche_tenue_habille.py -- corps_habille.glb sortie_dir
import bpy, bmesh, sys, math, os, mathutils
import numpy as np
V = mathutils.Vector
hab_f, out = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene; arm = bpy.data.objects['Armature']; corps = bpy.data.objects['SK_Hero']
H = 1.80
zc = min(v.co.z for v in corps.data.vertices)
def actif(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
avant = set(sc.objects); bpy.ops.import_scene.gltf(filepath=hab_f)
ms = [o for o in sc.objects if o not in avant and o.type == 'MESH']
for o in ms: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
hab = bpy.context.active_object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(hab.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(hab.data); bm.free()
co = np.array([v.co[:] for v in hab.data.vertices]); lo, hi = co.min(0), co.max(0); s = H / (hi[2] - lo[2]); c = (lo + hi) / 2
for v in hab.data.vertices: v.co = V(((v.co.x - c[0]) * s, (v.co.y - c[1]) * s, (v.co.z - lo[2]) * s + zc))
def milieu(o, k):
    p = np.array([v.co[:] for v in o.data.vertices if 0.25 < v.co.z < 0.40 and v.co.x * k > 0.02 and abs(v.co.x) < 0.35])
    return (p.min(0) + p.max(0)) / 2
dy = np.mean([milieu(corps, k)[1] - milieu(hab, k)[1] for k in (1, -1)])
for v in hab.data.vertices: v.co.y += dy

hab.name = 'Tenue'
actif(hab)
n = sum(len(p.vertices) - 2 for p in hab.data.polygons); print('HABILLE TRIS', n)
md = hab.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, 90000 / n); bpy.ops.object.modifier_apply(modifier=md.name)
# retire la tete / les cheveux du modele habille et ses mains (ceux du corps de base sont gardes)
bm = bmesh.new(); bm.from_mesh(hab.data)
def jeter(f):
    c = f.calc_center_median()
    if abs(c.x) > 0.655: return True
    if c.z > 1.575 and abs(c.x) < 0.20: return True
    return c.z > 1.50 and math.hypot(c.x, c.y - 0.014) < 0.068
bmesh.ops.delete(bm, geom=[f for f in bm.faces if jeter(f)], context='FACES')
vus = set(); petits = []
for f in bm.faces:                                  # miettes (meches de cheveux coupees)
    if f in vus: continue
    pile = [f]; vus.add(f); ile = []
    while pile:
        g = pile.pop(); ile.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h not in vus: vus.add(h); pile.append(h)
    if len(ile) < 60: petits += ile
bmesh.ops.delete(bm, geom=petits, context='FACES'); bm.to_mesh(hab.data); bm.free()
# texture : les clairs rosis redeviennent blancs (les rouges, satures, ne bougent pas) et les noirs sont debouches
for m in hab.data.materials:
    for t in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)]:
        im = t.image; W, Hh = im.size; px = np.empty(W * Hh * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
        rgb = px[:, :3]; mx = rgb.max(1); sat = (mx - rgb.min(1)) / np.maximum(mx, 1e-5)
        k = (np.clip((0.55 - sat) / 0.12, 0, 1) * np.clip((mx - 0.30) / 0.15, 0, 1))[:, None]
        lum = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
        blanc = np.clip(lum[:, None] * 1.06, 0, 0.93) * np.array([1.0, 0.975, 0.94], dtype=np.float32)
        rgb = rgb * (1 - k) + blanc * k
        px[:, :3] = rgb + 0.075 * (1 - np.clip(rgb, 0, 1)) ** 6
        im.pixels.foreach_set(px.ravel()); im.pack(); print('TEXTURE', im.name, W, Hh, 'blanchi', round(float(k.mean()), 3))
for g in corps.vertex_groups: hab.vertex_groups.new(name=g.name)
actif(hab)
md = hab.modifiers.new('t', 'DATA_TRANSFER'); md.object = corps; md.use_vert_data = True; md.data_types_verts = {'VGROUP_WEIGHTS'}
md.vert_mapping = 'POLYINTERP_NEAREST'; md.layers_vgroup_select_src = 'ALL'; md.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.modifier_apply(modifier=md.name)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=4); bpy.ops.object.mode_set(mode='OBJECT')
# pieces rigides : memes poids pour toute la zone, avec une transition courte
def rigide(dans, poids):
    g = {n: hab.vertex_groups[n] for n in poids}; nb = 0
    for v in hab.data.vertices:
        t = dans(v.co)
        if t <= 0: continue
        anciens = {hab.vertex_groups[x.group].name: x.weight for x in v.groups}
        for n in set(anciens) | set(poids):
            w = anciens.get(n, 0) * (1 - t) + poids.get(n, 0) * t
            hab.vertex_groups[n].add([v.index], w, 'REPLACE')
        nb += 1
    print('RIGIDE', nb, list(poids))
rampe = lambda x: max(0.0, min(1.0, x))
bvh_z = [v.co.copy() for v in corps.data.vertices]
kd = mathutils.kdtree.KDTree(len(bvh_z))
for i, p in enumerate(bvh_z): kd.insert(p, i)
kd.balance()
ecart = lambda p: kd.find(p)[2]                      # distance au corps nu
for k, sfx in ((1, 'l'), (-1, 'r')):
    # epaulettes : dessus de l'epaule, decolle du corps
    rigide(lambda p: rampe((ecart(p) - 0.018) / 0.01) if (0.12 < p.x * k < 0.30 and p.z > 1.40) else 0,
           {'upperarm_' + sfx: 0.45, 'clavicle_' + sfx: 0.55})
    # sacoches et dague : ce qui depasse loin de la hanche
    rigide(lambda p: rampe((ecart(p) - 0.035) / 0.012) if (p.x * k > 0.11 and abs(p.x) < 0.30 and 0.70 < p.z < 1.04) else 0,
           {'pelvis': 0.7, 'thigh_' + sfx: 0.3})
mo = hab.modifiers.new('a', 'ARMATURE'); mo.object = arm; hab.parent = arm
# ---------------------------------------------------------------- veste : piece a part (TRELLIS, texture conservee)
def importer(f, nom, faces):
    avant = set(sc.objects); bpy.ops.import_scene.gltf(filepath=f)
    ms = [o for o in sc.objects if o not in avant and o.type == 'MESH']
    for o in ms: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = nom; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = faces / sum(len(p.vertices) - 2 for p in o.data.polygons); bpy.ops.object.modifier_apply(modifier=md.name)
    return o
def doux(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
ve = importer('C:/AI/ComfyUI/ComfyUI/output/3d/veste_r1536_3_final_00001_.glb', 'Veste', 60000)
co = np.array([v.co[:] for v in ve.data.vertices]); lo, hi = co.min(0), co.max(0); c = (lo + hi) / 2
sx = 0.995 / (hi[0] - lo[0]); sz = (1.592 - 1.165) / (hi[2] - lo[2])
for v in ve.data.vertices: v.co = V(((v.co.x - c[0]) * sx, (v.co.y - c[1]) * sx, (v.co.z - lo[2]) * sz + 1.165))
def bande(o):
    q = np.array([v.co[:] for v in o.data.vertices if 1.19 < v.co.z < 1.30 and abs(v.co.x) < 0.13]); return q.min(0), q.max(0)
(a0, a1), (b0, b1) = bande(corps), bande(ve)
ky = (a1[1] - a0[1] + 0.036) / (b1[1] - b0[1])
for v in ve.data.vertices: v.co.y = (v.co.y - (b0[1] + b1[1]) / 2) * ky + (a0[1] + a1[1]) / 2
def centre_bras(o):
    q = np.array([v.co.z for v in o.data.vertices if 0.29 < abs(v.co.x) < 0.33 and v.co.z > 1.2]); return (q.min() + q.max()) / 2
dz = centre_bras(corps) - centre_bras(ve); print('VESTE ky', round(float(ky), 3), 'manches dz', round(float(dz), 3))
for v in ve.data.vertices: v.co.z += dz * doux((abs(v.co.x) - 0.13) / 0.12) * doux((v.co.z - 1.18) / 0.10)
bm = bmesh.new(); bm.from_mesh(ve.data)
for k in (1, -1):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k * 0.44, 0, 0), plane_no=(1, 0, 0))
bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > 0.44], context='FACES'); bm.to_mesh(ve.data); bm.free()
# rouge assombri, plus proche de l'illustration
for m in ve.data.materials:
    for t in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)]:
        im = t.image; Wv, Hv = im.size; q = np.empty(Wv * Hv * 4, dtype=np.float32); im.pixels.foreach_get(q); q = q.reshape(-1, 4)
        r, g, bl = q[:, 0], q[:, 1], q[:, 2]; k_ = np.clip((r - np.maximum(g, bl) * 1.8) / 0.08, 0, 1) * np.clip((r - 0.2) / 0.1, 0, 1)
        q[:, :3] *= np.stack([1 - 0.32 * k_, 1 - 0.20 * k_, 1 - 0.20 * k_], 1); im.pixels.foreach_set(q.ravel()); im.pack(); print('ROUGE', round(float(k_.mean()), 3))
# ancienne veste retiree ; les epaulieres (claires, sur l'epaule) restent
tx = next(n for n in hab.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)).image
W, Hh = tx.size; px = np.empty(W * Hh * 4, dtype=np.float32); tx.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
uvh = hab.data.uv_layers.active.data
def pale(p):
    q = sum((uvh[l].uv for l in p.loop_indices), mathutils.Vector((0, 0))) / p.loop_total
    c = px[int(q.y % 1 * Hh), int(q.x % 1 * W), :3]; m = c.max()
    return bool(m > 0.42 and (m - c.min()) / max(m, 1e-5) < 0.45)
epaule = {p.index for p in hab.data.polygons if 0.11 < abs(p.center.x) < 0.33 and p.center.z > 1.375 and pale(p)}
bm = bmesh.new(); bm.from_mesh(hab.data); bm.faces.ensure_lookup_table()
for _ in range(3):
    voisins = {g.index for i in epaule for v in bm.faces[i].verts for g in v.link_faces}
    epaule = {i for i in voisins if 0.10 < abs(bm.faces[i].calc_center_median().x) < 0.34 and bm.faces[i].calc_center_median().z > 1.365}
for k in (1, -1):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k * 0.415, 0, 0), plane_no=(1, 0, 0))
def vieille(f):
    c = f.calc_center_median()
    return 1.155 < c.z and abs(c.x) < 0.415
bmesh.ops.delete(bm, geom=[f for f in bm.faces if vieille(f)], context='FACES'); bm.to_mesh(hab.data); bm.free()
# ---------------------------------------------------------------- chemise : piece a part (TRELLIS), matiere repeinte
from mathutils.bvhtree import BVHTree
avant = set(sc.objects); bpy.ops.import_scene.gltf(filepath='C:/AI/ComfyUI/ComfyUI/output/3d/chemise_r1536_3_final_00001_.glb')
ms = [o for o in sc.objects if o not in avant and o.type == 'MESH']
for o in ms: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
ch = bpy.context.active_object; ch.name = 'Chemise'; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(ch.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(ch.data); bm.free()
md = ch.modifiers.new('d', 'DECIMATE'); md.ratio = 70000 / sum(len(p.vertices) - 2 for p in ch.data.polygons); bpy.ops.object.modifier_apply(modifier=md.name)
# broderie : reperee a sa teinte violette dans la texture d'origine, avant de la jeter
tn = next(n for n in ch.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links))
W, Hh = tn.image.size; px = np.empty(W * Hh * 4, dtype=np.float32); tn.image.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
uv = ch.data.uv_layers.active.data
violet = []
for p in ch.data.polygons:
    q = sum((uv[l].uv for l in p.loop_indices), mathutils.Vector((0, 0))) / p.loop_total
    c = px[int(q.y % 1 * Hh), int(q.x % 1 * W), :3]; violet.append(bool(c[2] > c[0] * 1.15 and c[2] > c[1] * 1.25))
co = np.array([v.co[:] for v in ch.data.vertices]); lo, hi = co.min(0), co.max(0); c = (lo + hi) / 2
sx = 1.04 / (hi[0] - lo[0]); sz = (1.548 - 1.00) / (hi[2] - lo[2])
for v in ch.data.vertices: v.co = V(((v.co.x - c[0]) * sx, (v.co.y - c[1]) * sz, (v.co.z - lo[2]) * sz + 1.00))
torse = np.array([v.co[:] for v in corps.data.vertices if 1.10 < v.co.z < 1.35 and abs(v.co.x) < 0.15])
moi = np.array([v.co[:] for v in ch.data.vertices if 1.10 < v.co.z < 1.35 and abs(v.co.x) < 0.15])
dy = (torse[:, 1].min() + torse[:, 1].max()) / 2 - (moi[:, 1].min() + moi[:, 1].max()) / 2
def lisse(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
for v in ch.data.vertices:                          # manches remontees a la hauteur des bras
    v.co.y += dy
    v.co.z += 0.062 * lisse((abs(v.co.x) - 0.12) / 0.13) * lisse((v.co.z - 1.16) / 0.12)
    v.co.z += 0.052 * lisse((v.co.z - 1.44) / 0.09) * (1 - lisse((abs(v.co.x) - 0.08) / 0.04))
def arbre(o, garder):
    return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons if garder(p)])
est_tete = corps.data.attributes.get('est_tete')
lissé = corps.copy(); lissé.data = corps.data.copy(); sc.collection.objects.link(lissé)     # corps sans les muscles
bm = bmesh.new(); bm.from_mesh(lissé.data)
for _ in range(25): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary and v.co.z < 1.47], factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(lissé.data); bm.free(); lissé.data.update()
peau = arbre(lissé, lambda p: not (est_tete and est_tete.data[p.index].value))
peau_v = arbre(lissé, lambda p: not (est_tete and est_tete.data[p.index].value))
for tour in range(4):
    for v in ch.data.vertices:
        q, n, i, d = peau.find_nearest(v.co)
        ecart = (v.co - q).dot(n)
        mini = 0.011 if v.co.z < 1.47 else 0.004
        if ecart < mini and d < 0.08: v.co += n * (mini - ecart)
    if tour < 3:
        bm = bmesh.new(); bm.from_mesh(ch.data)
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.18, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(ch.data); bm.free()
# veste et ceintures passent devant : la chemise est enfoncee puis retiree sous elles
dessus = arbre(hab, lambda p: not (abs(p.center.x) < 0.10 and p.center.y < 0.02 and p.center.z > 1.08))
dessus_v = arbre(ve, lambda p: True)
couvert = set()
for v in ch.data.vertices:
    q, n, i, d = peau.find_nearest(v.co)
    if v.co.z < 1.16:
        v.co = q + n * 0.003
    elif v.co.z < 1.47 and (dessus.ray_cast(q - n * 0.015, n, 0.085)[0] is not None or dessus_v.ray_cast(q - n * 0.015, n, 0.11)[0] is not None):
        couvert.add(v.index); v.co = q + n * 0.002
bm = bmesh.new(); bm.from_mesh(ch.data); bm.verts.ensure_lookup_table()
fond = {i for i in couvert if bm.verts[i].co.z > 1.17}
for _ in range(5): fond = {i for i in fond if all(e.other_vert(bm.verts[i]).index in fond for e in bm.verts[i].link_edges)}
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in fond for v in f.verts)], context='FACES')
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.10), plane_no=(0, 0, 1), clear_inner=True)
# manches et dessus d'epaules de la chemise : toujours sous la veste, donc retires
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: abs(c.x) > 0.17 or (abs(c.x) > 0.115 and c.z > 1.40))(f.calc_center_median())], context='FACES'); bm.to_mesh(ch.data); bm.free()
print('CHEMISE couvert', len(couvert))
bpy.data.objects.remove(lissé)
def peinture(nom, rvb, rug, metal):
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.diffuse_color = (*rvb, 1)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rvb, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    return m
ch.data.update()
bm = bmesh.new(); bm.from_mesh(ch.data); bm.faces.ensure_lookup_table(); bm.normal_update()
dedans = []
for f in bm.faces:
    c = f.calc_center_median(); q, n, i, d = peau_v.find_nearest(c)
    if c.z < 1.46 and f.normal.dot(n) < -0.15: dedans.append(f)
bmesh.ops.delete(bm, geom=dedans, context='FACES'); bm.to_mesh(ch.data); bm.free(); print('CHEMISE faces interieures retirees', len(dedans))
ch.data.materials.clear(); ch.data.materials.append(peinture('toile', (0.66, 0.62, 0.55), 0.85, 0.0)); ch.data.materials.append(peinture('broderie', (0.50, 0.31, 0.07), 0.4, 0.7))
for p in ch.data.polygons:
    x = p.center
    p.material_index = 1 if (x.y < 0 and ((abs(x.x) < 0.004 and 1.06 < x.z < 1.33) or (1.33 <= x.z < 1.49 and abs(abs(x.x) - (x.z - 1.33) * 0.42) < 0.0065))) else 0
    p.use_smooth = True
bm = bmesh.new(); bm.from_mesh(ch.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > 0.44], context='FACES'); bm.to_mesh(ch.data); bm.free()
# on retire du modele habille l'ancienne chemise (clairs du buste et interieur de l'ouverture de la veste)
tx = next(n for n in hab.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)).image
W, Hh = tx.size; px = np.empty(W * Hh * 4, dtype=np.float32); tx.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
uvh = hab.data.uv_layers.active.data
def ancienne(p):
    x = p.center
    if not (abs(x.x) < 0.19 and 0.99 < x.z < 1.56) or (x.z > 1.40 and abs(x.x) > 0.095): return False
    if x.y < 0.0 and x.z > 1.155 and abs(x.x) < 0.085 - max(0, x.z - 1.18) * 0.12: return True
    q = sum((uvh[l].uv for l in p.loop_indices), mathutils.Vector((0, 0))) / p.loop_total
    c = px[int(q.y % 1 * Hh), int(q.x % 1 * W), :3]; m = c.max()
    return bool(m > 0.42 and (m - c.min()) / max(m, 1e-5) < 0.45 and x.z > 1.155)
jeter_ = {p.index for p in hab.data.polygons if ancienne(p)}
bm = bmesh.new(); bm.from_mesh(hab.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in jeter_], context='FACES'); bm.to_mesh(hab.data); bm.free()
for g in corps.vertex_groups: ch.vertex_groups.new(name=g.name)
actif(ch)
md = ch.modifiers.new('t', 'DATA_TRANSFER'); md.object = corps; md.use_vert_data = True; md.data_types_verts = {'VGROUP_WEIGHTS'}
md.vert_mapping = 'POLYINTERP_NEAREST'; md.layers_vgroup_select_src = 'ALL'; md.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.modifier_apply(modifier=md.name)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=8); bpy.ops.object.mode_set(mode='OBJECT')
ch.modifiers.new('a', 'ARMATURE').object = arm; ch.parent = arm
print('CHEMISE broderie', sum(p.material_index for p in ch.data.polygons), 'ancienne retiree', len(jeter_))
# la veste passe par-dessus la chemise, puis recoit ses poids
ve.data.update(); dehors_ = [v.normal.copy() for v in ve.data.vertices]
for v in ve.data.vertices:
    q, n, i, d = peau_v.find_nearest(v.co)
    ecart = (v.co - q).dot(n); mini = 0.017 if dehors_[v.index].dot(n) > 0 else 0.012
    if v.co.z < 1.47 and ecart < mini and d < 0.05: v.co += n * (mini - ecart)
for g in corps.vertex_groups: ve.vertex_groups.new(name=g.name)
actif(ve)
md = ve.modifiers.new('t', 'DATA_TRANSFER'); md.object = corps; md.use_vert_data = True; md.data_types_verts = {'VGROUP_WEIGHTS'}
md.vert_mapping = 'POLYINTERP_NEAREST'; md.layers_vgroup_select_src = 'ALL'; md.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.modifier_apply(modifier=md.name)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=8); bpy.ops.object.mode_set(mode='OBJECT')
col_i = [v.index for v in ve.data.vertices if v.co.z > 1.485 and abs(v.co.x) < 0.14]
for g in ve.vertex_groups: g.remove(col_i)
ve.vertex_groups['spine_05'].add(col_i, 0.8, 'REPLACE'); ve.vertex_groups['neck_01'].add(col_i, 0.2, 'REPLACE')
ve.modifiers.new('a', 'ARMATURE').object = arm; ve.parent = arm
# ---------------------------------------------------------------- epaulieres : une piece TRELLIS posee sur la veste + son miroir
ep = importer('C:/AI/ComfyUI/ComfyUI/output/3d/epau_r1536_3_final_00001_.glb', 'Epauliere_l', 6000)
co = np.array([v.co[:] for v in ep.data.vertices]); lo, hi = co.min(0), co.max(0); c = (lo + hi) / 2; dim = hi - lo
R = mathutils.Matrix.Rotation(math.radians(16), 3, 'Y')           # bord exterieur vers le bas
for v in ep.data.vertices:
    q = v.co - V(c); q = V((q.x * 0.172 / dim[0], q.y * 0.205 / dim[1], q.z * 0.112 / dim[2]))
    v.co = R @ V((q.y, -q.x, q.z))                                # +Y du modele (lame) -> vers le bras
haut = [v.co for v in ve.data.vertices if 0.18 < v.co.x < 0.23]
z_h = max(p.z for p in haut); y_h = sum(p.y for p in haut) / len(haut)
z_e = max(v.co.z for v in ep.data.vertices)
for v in ep.data.vertices: v.co += V((0.218, y_h, z_h + 0.050 - z_e))
print('EPAULIERE haut veste', round(z_h, 3), 'y', round(y_h, 3))
autre = ep.copy(); autre.data = ep.data.copy(); autre.name = 'Epauliere_r'; sc.collection.objects.link(autre)
for v in autre.data.vertices: v.co.x = -v.co.x
autre.data.flip_normals()
for o, sfx in ((ep, 'l'), (autre, 'r')):
    o.vertex_groups.clear()
    for n, w in (('upperarm_' + sfx, 0.45), ('clavicle_' + sfx, 0.55)): o.vertex_groups.new(name=n).add(range(len(o.data.vertices)), w, 'REPLACE')
    o.modifiers.new('a', 'ARMATURE').object = arm; o.parent = arm
# corps : ne garder que tete, cou et mains
GANT = bpy.data.materials.new('gant'); GANT.use_nodes = True
b = next(n for n in GANT.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (0.013, 0.010, 0.010, 1); b.inputs['Roughness'].default_value = 0.65; GANT.diffuse_color = (0.013, 0.010, 0.010, 1)
bm = bmesh.new(); bm.from_mesh(corps.data); tete = bm.faces.layers.bool.get('est_tete')
def cache(f):
    c = f.calc_center_median()
    if tete and f[tete]: return False
    if abs(c.x) > 0.645: return False
    return not (c.z > 1.49 and abs(c.x) < 0.10)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if cache(f)], context='FACES'); bm.to_mesh(corps.data); bm.free()
corps.data.materials.append(GANT); ig = len(corps.data.materials) - 1
for p in corps.data.polygons:
    if 0.645 < abs(p.center.x) < 0.755: p.material_index = ig
tri = sum(len(p.vertices) - 2 for o in sc.objects if o.type == 'MESH' for p in o.data.polygons)
toile = bpy.data.materials['toile']; corps.data.materials.append(toile); it = len(corps.data.materials) - 1
est = corps.data.attributes.get('est_tete'); nb = 0
for p in corps.data.polygons:
    c = p.center
    if 1.46 < c.z < 1.565 and abs(c.x) < 0.11 and not (est and est.data[p.index].value): p.material_index = it; nb += 1
print('COU', nb)
tete_v = {i for p in corps.data.polygons if est and est.data[p.index].value for i in p.vertices}
pivot = V((0, 0.014, 1.53))
for i in tete_v: corps.data.vertices[i].co = pivot + (corps.data.vertices[i].co - pivot) * 1.06
corps.data.update(); print('TETE', len(tete_v), 'haut', round(max(v.co.z for v in corps.data.vertices), 3))
print('PIECES', sorted(o.name for o in sc.objects if o.type == 'MESH')); print('TRIS', tri)
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_tenue.blend')

# ---------------------------------------------------------------- controle
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = sc.render.resolution_y = 1000
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0.55, 0.55, 0.58, 1)
for nom, e, rx, rz in (('s1', 2.6, 52, -35), ('s2', 1.0, 65, 120)):
    l = bpy.data.objects.new(nom, bpy.data.lights.new(nom, 'SUN')); l.data.energy = e
    l.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(l)
cam = bpy.data.cameras.new('cq'); cam.type = 'ORTHO'; co_ = bpy.data.objects.new('cq', cam); sc.collection.objects.link(co_); sc.camera = co_
arm.hide_render = True
def rot(bone, axe, deg):
    pb = arm.pose.bones[bone]; m = arm.matrix_world @ pb.bone.matrix_local
    ax = (m.to_3x3().inverted() @ V(axe)).normalized(); pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = mathutils.Quaternion(ax, math.radians(deg)) @ pb.rotation_quaternion
def voir(nom, az, z=0.92, ech=1.95):
    a = math.radians(az); d = V((math.sin(a), -math.cos(a), 0))
    cam.ortho_scale = ech; co_.location = V((0, 0, z)) + d * 6; co_.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/tn_{nom}.png'; bpy.ops.render.render(write_still=True)
def repos():
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
repos()
voir('a0', 0); voir('a1', 315); voir('a2', 180); voir('a3', 90)
voir('b0', 0, 1.30, 0.75); voir('b1', 315, 1.30, 0.75); voir('b2', 0, 0.85, 0.75); voir('b3', 180, 1.30, 0.75)
rot('upperarm_l', (0, 1, 0), 55); rot('upperarm_r', (0, 1, 0), -55); voir('c0', 0); voir('c1', 315)
repos()
rot('thigh_l', (1, 0, 0), -55); rot('calf_l', (1, 0, 0), 70); rot('thigh_r', (1, 0, 0), 25); rot('calf_r', (1, 0, 0), 30)
rot('upperarm_l', (0, 1, 0), 60); rot('upperarm_r', (0, 1, 0), -60); rot('upperarm_l', (1, 0, 0), 30); rot('upperarm_r', (1, 0, 0), -35)
rot('lowerarm_l', (1, 0, 0), -60); rot('lowerarm_r', (1, 0, 0), -60)
voir('c2', 315); voir('c3', 90)
# frappe lourde : bras leves devant, coudes plies, buste tourne
repos()
rot('spine_03', (0, 0, 1), 25); rot('upperarm_l', (0, 0, 1), -95); rot('upperarm_r', (0, 0, 1), 65); rot('upperarm_l', (1, 0, 0), -35); rot('upperarm_r', (1, 0, 0), -45)
rot('lowerarm_l', (0, 0, 1), -50); rot('lowerarm_r', (0, 0, 1), 60)
voir('d0', 0, 1.25, 1.1); voir('d1', 315, 1.25, 1.1); voir('d2', 45, 1.25, 1.1); voir('d3', 180, 1.25, 1.1)
