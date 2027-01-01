# Habille le Colosse : blender -b rig/rig_03b.blend -P habille.py -- <dossier_pieces> <sortie.blend> <dossier_apercus>
# Chaque piece est placee d'apres sa boite (pixels) sur la vue de face 05_face.png (1024 px, superposable au corps nu).
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

pieces, sortie, apercus = sys.argv[sys.argv.index('--') + 1:][:3]
S = 1.80 / 945; CX_PX = 532; SOL_PX = 995
corps = bpy.data.objects['SK_Hero']; arm = bpy.data.objects['Armature']
sc = bpy.context.scene

def coords(o): return [o.matrix_world @ v.co for v in o.data.vertices]
def bornes(pts): return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))
base = coords(corps)
tr = [p for p in base if abs(p.z - 1.2) < 0.02 and abs(p.x) < 0.3]
CX = (min(p.x for p in tr) + max(p.x for p in tr)) / 2
def X(px): return CX + (px - CX_PX) * S
def Z(py): return (SOL_PX - py) * S

def centre_y(z0, z1, x0, x1):
    p = [v.y for v in base if z0 < v.z < z1 and x0 < v.x < x1]
    return (min(p) + max(p)) / 2 if p else 0.0

def importer(nom, tris):
    avant = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(pieces, nom + '.glb'))
    nv = [o for o in sc.objects if o not in avant]
    ms = [o for o in nv if o.type == 'MESH']
    for o in ms:
        m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = nom
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for x in nv:
        if x != o:
            try: bpy.data.objects.remove(x)
            except ReferenceError: pass
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    n = len(o.data.polygons)
    if n > tris:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bpy.ops.object.modifier_apply(modifier=m.name)
    return o

def moitie(o, signe):
    c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c)
    xs = [v.co.x for v in c.data.vertices]; mid = (min(xs) + max(xs)) / 2
    bm = bmesh.new(); bm.from_mesh(c.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.x - mid) * signe < 0], context='VERTS')
    bm.to_mesh(c.data); bm.free()
    return c

def boite(o, x0, x1, y0, y1, prof=1.0, corps_prof=0):
    lo, hi = bornes([v.co for v in o.data.vertices])
    sx = (X(x1) - X(x0)) / (hi.x - lo.x); sz = (Z(y0) - Z(y1)) / (hi.z - lo.z); sy = sx * prof
    tr_ = [v.y for v in base if Z(y1) < v.z < Z(y0) and abs(v.x - CX) < 0.16]
    if corps_prof and tr_:   # assez profond pour contenir le corps
        bas_, haut_ = sorted(tr_)[len(tr_) // 20], sorted(tr_)[-len(tr_) // 20]
        sy = max(sy, (haut_ - bas_) * corps_prof / (hi.y - lo.y))
    print('BOITE', o.name, 'sx', round(sx, 3), 'sy', round(sy, 3), 'sz', round(sz, 3))
    c = (lo + hi) / 2
    cible = Vector(((X(x0) + X(x1)) / 2, centre_y(Z(y1), Z(y0), X(x0), X(x1)), (Z(y0) + Z(y1)) / 2))
    for v in o.data.vertices:
        d = v.co - c; v.co = cible + Vector((d.x * sx, d.y * sy, d.z * sz))

def arbre(objets):
    vs, fs = [], []
    for o in objets:
        n = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]
        fs += [[n + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)

def degager(o, t, marge, portee=0.07):
    n = 0
    for v in o.data.vertices:
        loc, nor, _, d = t.find_nearest(v.co, portee)
        if loc is None: continue
        h = (v.co - loc).dot(nor)
        if h < marge:
            v.co = loc + nor * marge; n += 1
    print('DEGAGE', o.name, n, '/', len(o.data.vertices))

def poids_du_corps(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for g in corps.vertex_groups: o.vertex_groups.new(name=g.name)
    m = o.modifiers.new('p', 'DATA_TRANSFER'); m.object = corps
    m.use_vert_data = True; m.data_types_verts = {'VGROUP_WEIGHTS'}; m.vert_mapping = 'POLYINTERP_NEAREST'
    m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'
    bpy.ops.object.modifier_apply(modifier=m.name)

def poids_fixes(o, parts):
    o.vertex_groups.clear()
    for nom, w in parts:
        o.vertex_groups.new(name=nom).add(list(range(len(o.data.vertices))), w, 'REPLACE')

def os_(nom): return arm.matrix_world @ arm.data.bones[nom].head_local

# --- pantalon, bottes, tunique
pant = importer('pantalon', 24000); boite(pant, 394, 698, 392, 805, corps_prof=1.15)
poids_du_corps(pant)
bt = importer('bottes', 30000)
bottes = []
for signe, (x0, x1) in ((-1, (373, 490)), (1, (610, 735))):
    b = moitie(bt, signe); boite(b, x0, x1, 732, 998, 1.15)
    poids_du_corps(b); bottes.append(b)
bpy.data.objects.remove(bt)
tun = importer('tunique', 40000); boite(tun, 438, 641, 170, 408, corps_prof=1.28)
poids_du_corps(tun)
# --- jupe : par-dessus pantalon et tunique, poids bassin -> cuisses selon la hauteur
jupe = importer('jupe', 36000); boite(jupe, 383, 697, 350, 685, corps_prof=1.3)
jupe.vertex_groups.clear()
G = {n: jupe.vertex_groups.new(name=n) for n in ('pelvis', 'thigh_l', 'thigh_r')}
haut, bas = Z(430), Z(685)
for v in jupe.data.vertices:
    k = max(0.0, min(1.0, (haut - v.co.z) / (haut - bas))) * 0.65
    cote = max(0.0, min(1.0, 0.5 + (v.co.x - CX) / 0.16))   # +X = gauche du personnage
    G['pelvis'].add([v.index], 1 - k, 'REPLACE')
    if k * cote > 0: G['thigh_l'].add([v.index], k * cote, 'REPLACE')
    if k * (1 - cote) > 0: G['thigh_r'].add([v.index], k * (1 - cote), 'REPLACE')
# --- epauliere (epaule droite = -X)
ep = importer('epauliere', 14000); boite(ep, 383, 495, 150, 248)
# plaque presque plate : cintree autour de l'axe du bras, de l'avant (bas) vers l'arriere en passant par le dessus
lo_, hi_ = bornes([v.co for v in ep.data.vertices])
axe_y = os_('upperarm_r').y; axe_z = os_('upperarm_r').z - 0.005; ym = (lo_.y + hi_.y) / 2
for v in ep.data.vertices:
    u = (v.co.z - lo_.z) / (hi_.z - lo_.z)
    th = math.radians(-10 + 140 * u)
    x = v.co.x
    R = 0.108 + 0.022 * max(0.0, min(1.0, (x + 0.25) / 0.15)) + max(-0.012, min(0.03, (ym - v.co.y) * 0.5))
    v.co = Vector((x - 0.015, axe_y - R * math.cos(th), axe_z + R * math.sin(th)))
poids_fixes(ep, (('upperarm_r', 0.55), ('clavicle_r', 0.45)))
# --- brassards : partie avant-bras de la piece, alignee sur l'os, rayon ajuste au bras
br = importer('brassards', 24000)
brassards = []
for signe, s in ((-1, 'r'), (1, 'l')):
    b = moitie(br, signe); b.name = 'brassard_' + s
    pts = [v.co.copy() for v in b.data.vertices]
    c = sum(pts, Vector()) / len(pts)
    M = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
    for p in pts:
        d = p - c
        for i in range(3):
            for j in range(3): M[i][j] += d[i] * d[j]
    axe = Vector((1, 0, 1))
    for _ in range(60): axe = (M @ axe).normalized()
    if axe.z > 0: axe = -axe          # du coude (haut de l'image) vers les doigts (bas)
    t = [(p - c).dot(axe) for p in pts]; t0, t1 = min(t), max(t); L = t1 - t0
    coupe = t0 + 0.68 * L             # au-dela : la main gantee, laissee a celle du corps
    bm = bmesh.new(); bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co - c).dot(axe) > coupe], context='VERTS')
    bm.to_mesh(b.data); bm.free()
    e, w = os_('lowerarm_' + s), os_('hand_' + s); cible = (w - e).normalized()
    ra = sorted(((p - c) - axe * (p - c).dot(axe)).length for p, tt in zip(pts, t) if tt <= coupe); ra = ra[len(ra) // 2]
    rb = [((p - e) - cible * (p - e).dot(cible)).length for p in base if 0.25 < (p - e).dot(cible) / (w - e).length < 0.75]
    rb = sorted(r for r in rb if r < 0.12); rb = rb[int(len(rb) * 0.8)]
    rh = sorted(((p - c) - axe * (p - c).dot(axe)).length for p, tt in zip(pts, t) if tt <= coupe); rh = rh[int(len(rh) * 0.8)]
    R = axe.rotation_difference(cible).to_matrix()
    ka = (w - e).length * 0.95 / (coupe - t0); kr = rb * 1.22 / rh
    for v in b.data.vertices:
        d = v.co - c; a = d.dot(axe); rad = d - axe * a
        v.co = e + cible * ((a - t0) * ka + 0.05 * (w - e).length) + (R @ rad) * kr
    print('BRAS', s, 'axial', round(ka, 3), 'radial', round(kr, 3))
    poids_fixes(b, (('lowerarm_' + s, 1.0),)); brassards.append(b)
bpy.data.objects.remove(br)
# --- corps : retirer la peau couverte (habit juste au-dessus ou juste au-dessous), les vetements ne sont pas deformes
def cacher(t, garde):
    bm = bmesh.new(); bm.from_mesh(corps.data); bm.normal_update()
    caches = set()
    for v in bm.verts:
        if not garde(v.co): continue
        n = v.normal
        if t.ray_cast(v.co - n * 0.002, n, 0.08)[0] or t.ray_cast(v.co, -n, 0.07)[0]: caches.add(v)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in caches for v in f.verts)], context='FACES')
    print('CACHE', len(caches)); bm.to_mesh(corps.data); bm.free()
cacher(arbre([pant, tun, jupe] + bottes), lambda p: p.z < Z(180) and abs(p.x - CX) < (0.19 if p.z > Z(400) else 0.45))
bm = bmesh.new(); bm.from_mesh(corps.data)   # pieds : toujours dans les bottes
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < Z(850)], context='VERTS'); bm.to_mesh(corps.data); bm.free()

habits = [pant, tun, jupe, ep] + bottes + brassards
for o in habits:
    for m in o.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    for nom in ('Metallic', 'Roughness'):
                        for l in list(n.inputs[nom].links): m.node_tree.links.remove(l)
                    n.inputs['Metallic'].default_value = 0.0; n.inputs['Roughness'].default_value = 0.85
bpy.ops.object.select_all(action='DESELECT')
for o in habits: o.select_set(True)
corps.select_set(True); bpy.context.view_layer.objects.active = corps
bpy.ops.object.join()
corps.parent = arm
if not any(m.type == 'ARMATURE' for m in corps.modifiers):
    corps.modifiers.new('a', 'ARMATURE').object = arm
bpy.ops.object.shade_smooth()
print('TRIS', sum(len(p.vertices) - 2 for p in corps.data.polygons), 'sans poids', sum(1 for v in corps.data.vertices if not v.groups))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=sortie)

cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 1000
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
for nom, az, z, ech in (('face', 0, 0.92, 1.95), ('quart', 315, 0.92, 1.95), ('profil', 90, 0.92, 1.95), ('dos', 180, 0.92, 1.95), ('buste', 330, 1.52, 0.75)):
    a = math.radians(az); d = Vector((math.sin(a), -math.cos(a), 0))
    cam.ortho_scale = ech; co.location = Vector((0, 0, z)) + d * 5
    co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{apercus}/h_{nom}.png'; bpy.ops.render.render(write_still=True)
