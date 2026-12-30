# Tenue complete du heros sur le corps de base rigge. Vetements souples = coques tirees de la surface du corps (memes poids),
# bords coupes au plan, couleurs franches ; pieces rigides = bottes / epaulettes du modele habille + accessoires construits.
# blender -b rig_03b.blend -P fiche_tenue.py -- corps_habille.glb sortie_dir
import bpy, bmesh, sys, math, os, mathutils
import numpy as np
V = mathutils.Vector
hab_f, out = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene; arm = bpy.data.objects['Armature']; corps = bpy.data.objects['SK_Hero']
H = 1.80
zc = min(v.co.z for v in corps.data.vertices)
os_ = lambda n: arm.data.bones[n].head_local.copy()

# ---------------------------------------------------------------- matieres
def lin(c): return tuple(((x / 255) / 12.92 if x / 255 <= 0.04045 else (((x / 255) + 0.055) / 1.055) ** 2.4) for x in c)
def mat(nom, rvb, rug=0.85, metal=0.0, grain=0.12, echelle=55.0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    c = lin(rvb); m.diffuse_color = (*c, 1); m.roughness = rug
    b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = echelle; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    rmp = nt.nodes.new('ShaderNodeValToRGB')
    rmp.color_ramp.elements[0].position = 0.3; rmp.color_ramp.elements[0].color = (*[x * (1 - grain) for x in c], 1)
    rmp.color_ramp.elements[1].position = 0.7; rmp.color_ramp.elements[1].color = (*[min(1, x * (1 + grain)) for x in c], 1)
    nt.links.new(nz.outputs['Fac'], rmp.inputs['Fac']); nt.links.new(rmp.outputs['Color'], b.inputs['Base Color'])
    return m
BLANC = mat('blanc', (222, 214, 204), 0.85, grain=0.06)
NOIR = mat('noir_veste', (40, 33, 32), 0.75)
ROUGE = mat('rouge', (132, 36, 32), 0.8)
CUIR = mat('cuir', (98, 58, 38), 0.6, grain=0.22)
CUIR_F = mat('cuir_fonce', (58, 38, 30), 0.6, grain=0.2)
PANT = mat('pantalon', (50, 38, 34), 0.9)
OR = mat('or', (186, 150, 92), 0.38, 0.85, grain=0.08)
GANT = mat('gant', (30, 26, 26), 0.65)

# ---------------------------------------------------------------- corps decoupe une fois pour toutes (bords nets)
def ouverture(z): return 0.095 - (z - 1.18) * 0.1475          # demi-largeur de la veste ouverte
base = corps.copy(); base.data = corps.data.copy(); base.name = 'base'; sc.collection.objects.link(base)
bm = bmesh.new(); bm.from_mesh(base.data)
def coupe(co, no):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
for z in (1.385, 1.392, 1.397, 1.404, zc + 0.36, zc + 0.455, zc + 0.515, 0.62, 0.652, 0.70, 0.742, 0.80, 0.98, 0.985, 1.02, 1.058, 1.18, 1.198, 1.485):
    coupe((0, 0, z), (0, 0, 1))
for x in (0.006, 0.125, 0.138, 0.235, 0.242, 0.292, 0.305, 0.17, 0.19, 0.255, 0.283, 0.40, 0.49, 0.545, 0.575, 0.592, 0.655, 0.755):
    for k in (1, -1): coupe((k * x, 0, 0), (1, 0, 0))
for k in (1, -1):
    for d in (0.0, 0.026, 0.034): coupe((k * (ouverture(1.18) + d), 0, 1.18), (k, 0, 0.1475))
for d in (-0.017, 0.017): coupe((0, 0, 0.955 + d), (-0.22, 0, 1))
coupe((0.015, 0, 0.985), (1.55, 0, 1)); coupe((0.15, 0, 0), (1, 0, 0)); coupe((0.015, 0, 0), (1, 0, 0))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.to_mesh(base.data); bm.free()

def coque(nom, garder, couleur, decal, lisser=8, epais=0.0):
    """garder(c) -> bool ; couleur(c) -> materiau ; decal(c) -> metres le long de la normale"""
    o = base.copy(); o.data = base.data.copy(); o.name = nom; sc.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not garder(f.calc_center_median())], context='FACES')
    mats = []                                     # couleur choisie AVANT lissage : les lisieres suivent les coupes
    for f in bm.faces:
        m = couleur(f.calc_center_median())
        if m not in mats: mats.append(m)
        f.material_index = mats.index(m)
    lisiere = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index]
    ligne = {}
    for e in lisiere:
        for a_, b_ in ((e.verts[0], e.verts[1]), (e.verts[1], e.verts[0])): ligne.setdefault(a_, []).append(b_)
    interieur = [v for v in bm.verts if not v.is_boundary and v not in ligne]
    for _ in range(lisser):                       # efface les muscles sans bouger les bords
        bmesh.ops.smooth_vert(bm, verts=interieur, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for _ in range(12):                           # galons droits : les lisieres de couleur sont lissees le long d'elles-memes
        nv = {v: v.co * 0.5 + (vo[0].co + vo[1].co) * 0.25 for v, vo in ligne.items() if len(vo) == 2 and not v.is_boundary}
        for v, p in nv.items(): v.co = p
    bord = [v for v in bm.verts if v.is_boundary]
    for _ in range(6):                            # regularise la ligne du bord (le long du bord seulement)
        nv = {}
        for v in bord:
            vo = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(vo) == 2: nv[v] = v.co * 0.5 + (vo[0].co + vo[1].co) * 0.25
        for v, p in nv.items(): v.co = p
    bm.normal_update()
    nor = {v: v.normal.copy() for v in bm.verts}
    for _ in range(5):                            # normales adoucies : pas de piques au decollement
        nor = {v: sum((nor[e.other_vert(v)] for e in v.link_edges), nor[v].copy()).normalized() for v in bm.verts}
    vec = {v: nor[v] * decal(v.co) for v in bm.verts}
    for v, d in vec.items(): v.co += d
    for f in bm.faces: f.smooth = True
    bm.to_mesh(o.data); bm.free()
    index = [p.material_index for p in o.data.polygons]
    o.data.materials.clear()
    for m in mats: o.data.materials.append(m)
    for p, i in zip(o.data.polygons, index): p.material_index = i
    if epais:
        md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = epais; md.offset = 1
        bpy.context.view_layer.objects.active = o
        while o.modifiers[0] != md: bpy.ops.object.modifier_move_up(modifier=md.name)
        bpy.ops.object.modifier_apply(modifier=md.name)
    return o

bras = lambda c: abs(c.x) >= 0.17 and c.z > 1.27
tronc = lambda c, z0, z1: z0 < c.z < z1 and abs(c.x) < 0.19
devant = lambda c: c.y < 0.035

# chemise blanche : buste + haut des bras
def cachee(c):
    if bras(c) and abs(c.x) < 0.385: return True
    return 1.215 < c.z < 1.47 and not (c.y < 0.035 and abs(c.x) < ouverture(c.z) + 0.035)
coque('Chemise', lambda c: (tronc(c, 0.98, 1.50) or (bras(c) and abs(c.x) < 0.40)) and not cachee(c),
      lambda c: OR if (devant(c) and abs(c.x) < 0.006 and 1.06 < c.z < 1.40) else BLANC, lambda c: 0.006, 90)
# veste courte ouverte, revers et ourlet rouges, galon or
def g_veste(c):
    if bras(c) and abs(c.x) < 0.40: return True
    return tronc(c, 1.18, 1.485) and not (devant(c) and abs(c.x) < ouverture(c.z))
def c_veste(c):
    if not bras(c) and devant(c):
        d = abs(c.x) - ouverture(c.z)
        if d < 0.026: return ROUGE
        if d < 0.034: return OR
    if not bras(c) and c.z < 1.198: return ROUGE
    if 0.255 < abs(c.x) < 0.283: return CUIR
    if abs(c.x) > 0.375: return ROUGE
    return NOIR
coque('Veste', g_veste, c_veste, lambda c: 0.022 if 0.255 < abs(c.x) < 0.283 else 0.018, 90, 0.004)
# manches blanches retroussees (bouffantes, avec plis)
coque('Manches', lambda c: bras(c) and 0.40 <= abs(c.x) < 0.49, lambda c: BLANC,
      lambda c: 0.010 + 0.018 * math.sin(math.pi * min(1, max(0, (abs(c.x) - 0.39) / 0.11))) + 0.004 * math.sin((abs(c.x) - 0.40) * 290), 4, 0.003)
# poignets rouges, brassards de cuir a sangles, mitaines
def c_bras(c):
    x = abs(c.x)
    if x < 0.545: return ROUGE
    if x < 0.655: return CUIR if 0.575 < x < 0.592 else CUIR_F
    return GANT
def d_bras(c):
    x = abs(c.x)
    if x < 0.545: return 0.016
    if x < 0.655: return 0.014 if 0.575 < x < 0.592 else 0.009
    return 0.0035
coque('Brassards', lambda c: bras(c) and 0.49 <= abs(c.x) < 0.655, c_bras, d_bras, 2)
# pantalon, sangles de cuisse, revers de botte
coque('Pantalon', lambda c: zc + 0.36 < c.z < 1.02 and abs(c.x) < 0.30, lambda c: PANT,
      lambda c: 0.007 + 0.006 * max(0, min(1, (0.90 - c.z) / 0.4)), 10)
def sangle(c):
    return (c.x > 0 and (0.62 < c.z < 0.652 or 0.70 < c.z < 0.742)) or (c.x < 0 and 0.70 < c.z < 0.742)
coque('Sangles', lambda c: sangle(c) and abs(c.x) < 0.30, lambda c: CUIR, lambda c: 0.022, 4, 0.004)
coque('Revers_bottes', lambda c: zc + 0.455 < c.z < zc + 0.515 and abs(c.x) < 0.45, lambda c: CUIR_F, lambda c: 0.030, 12, 0.006)
# ceintures (la seconde, inclinee) et pan de tissu blanc sur la hanche gauche
coque('Ceinture', lambda c: 0.985 < c.z < 1.058 and abs(c.x) < 0.30, lambda c: CUIR, lambda c: 0.024, 14, 0.006)
coque('Ceinture_basse', lambda c: abs(c.z - (0.955 + 0.22 * c.x)) < 0.017 and abs(c.x) < 0.30 and c.z < 0.99, lambda c: CUIR_F, lambda c: 0.027, 8, 0.004)
coque('Pan', lambda c: devant(c) and 0.80 < c.z < 0.985 and 0.015 < c.x < 0.15 and c.z > 0.985 - (c.x - 0.015) * 1.55,
      lambda c: BLANC, lambda c: 0.019 + 0.004 * math.sin(c.x * 260), 6, 0.003)

# ---------------------------------------------------------------- epaulettes : calotte + lame basse, galon or
ARGENT = mat('argent', (190, 186, 182), 0.55, 0.6, grain=0.08)
def plaque(nom, x0, x1, zmin, dec, poids_bras):
    dans = lambda c: x0 < abs(c.x) < x1 and c.z > zmin
    galon = lambda c: OR if (abs(c.x) > x1 - 0.013 or c.z < zmin + 0.012) else ARGENT
    for k, sfx in ((1, 'l'), (-1, 'r')):
        o = coque(f'{nom}_{sfx}', lambda c: c.x * k > 0 and dans(c), galon,
                  lambda c: dec + 0.016 * math.sin(math.pi * min(1, max(0, (abs(c.x) - x0) / (x1 - x0)))), 25, 0.007)
        o.vertex_groups.clear()
        for n, w in (('upperarm_' + sfx, poids_bras), ('clavicle_' + sfx, 1 - poids_bras)):
            o.vertex_groups.new(name=n).add(range(len(o.data.vertices)), w, 'REPLACE')
plaque('Epaulette', 0.125, 0.255, 1.392, 0.027, 0.4)
plaque('Epaulette_lame', 0.235, 0.305, 1.385, 0.024, 0.85)

# ---------------------------------------------------------------- pieces construites
def lier(o, poids):
    for n, w in poids.items():
        (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add(range(len(o.data.vertices)), w, 'REPLACE')
    mo = o.modifiers.new('a', 'ARMATURE'); mo.object = arm; o.parent = arm
def objet(nom, verts, faces, materiaux, idx=None, poids=None, biseau=0.0):
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o)
    for m in materiaux: me.materials.append(m)
    if idx:
        for p, i in zip(me.polygons, idx): p.material_index = i
    if biseau:
        md = o.modifiers.new('b', 'BEVEL'); md.width = biseau; md.segments = 2
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
    if poids: lier(o, poids)
    return o
def boite(nom, centre, dim, m, poids, biseau=0.008, rz=0.0, bas=1.0):
    cx, cy, cz = centre; a, b, c = (d / 2 for d in dim); R = mathutils.Matrix.Rotation(rz, 3, 'Z')
    vs = []
    for z, k in ((-c, bas), (c, 1.0)):
        for x, y in ((-a, -b), (a, -b), (a, b), (-a, b)): vs.append(V((cx, cy, cz)) + R @ V((x * k, y * k, z)))
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return objet(nom, vs, fs, [m], poids=poids, biseau=biseau)

def surface(z, x, dz=0.02):
    """y le plus en avant et x max du corps a la hauteur z"""
    p = [v.co for v in corps.data.vertices if abs(v.co.z - z) < dz and abs(v.co.x - x) < 0.025]
    return min(q.y for q in p) if p else -0.1
def flanc(z, k):
    return max(k * v.co.x for v in corps.data.vertices if abs(v.co.z - z) < 0.02 and abs(v.co.x) < 0.26)

PEL = {'pelvis': 1.0}
# boucle de ceinture
yb = surface(1.02, 0.0) - 0.036
def disque(nom, centre, r, n, ep, m, poids, rot=0.0):
    cx, cy, cz = centre; vs = []
    for y in (cy, cy + ep):
        for i in range(n):
            a = rot + 2 * math.pi * i / n; vs.append(V((cx + r * math.cos(a), y, cz + r * math.sin(a))))
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return objet(nom, vs, fs, [m], poids=poids, biseau=0.0025)
disque('Boucle', (0, yb, 1.022), 0.046, 8, 0.012, OR, PEL, math.pi / 8)
disque('Boucle_creux', (0, yb - 0.003, 1.022), 0.030, 8, 0.006, CUIR_F, PEL, math.pi / 8)
disque('Boucle_coeur', (0, yb - 0.008, 1.022), 0.019, 4, 0.006, OR, PEL, math.pi / 2)
# sacoches et fourreau
for nom, k, z, dim in (('Sacoche_D', -1, 0.915, (0.05, 0.085, 0.125)), ('Sacoche_G', 1, 0.955, (0.058, 0.10, 0.095))):
    x = k * (flanc(z, k) + dim[0] / 2 + 0.008)
    boite(nom, (x, 0.0, z), dim, CUIR_F, PEL, 0.012)
    boite(nom + '_rabat', (x + k * 0.004, 0.0, z + dim[2] / 2 - 0.022), (dim[0] + 0.01, dim[1] + 0.008, 0.045), CUIR, PEL, 0.008)
    boite(nom + '_bouton', (x + k * (dim[0] / 2 + 0.012), 0.0, z + dim[2] / 2 - 0.038), (0.008, 0.018, 0.018), OR, PEL, 0.003)
xd = flanc(0.80, 1) + 0.045
boite('Fourreau', (xd, -0.005, 0.80), (0.026, 0.050, 0.24), CUIR, {'thigh_l': 0.8, 'pelvis': 0.2}, 0.008, bas=0.45)
boite('Dague_garde', (xd, -0.005, 0.927), (0.034, 0.085, 0.016), OR, {'thigh_l': 0.8, 'pelvis': 0.2}, 0.004)
boite('Dague_poignee', (xd, -0.005, 0.975), (0.022, 0.028, 0.085), CUIR_F, {'thigh_l': 0.8, 'pelvis': 0.2}, 0.008)
# poche de cuisse droite, boucles des sangles
xc = -(flanc(0.72, -1) + 0.022)
boite('Poche_cuisse', (xc, 0.0, 0.70), (0.035, 0.07, 0.115), CUIR_F, {'thigh_r': 1.0}, 0.010)
for i, (k, z) in enumerate(((1, 0.636), (1, 0.721), (-1, 0.721))):
    x = k * 0.135; y = surface(z, x) - 0.030
    boite(f'Boucle_sangle{i}', (x, y, z), (0.036, 0.008, 0.040), OR, {'thigh_l' if k > 0 else 'thigh_r': 1.0}, 0.003)
    boite(f'Boucle_sangle{i}_c', (x, y - 0.004, z), (0.020, 0.006, 0.022), CUIR, {'thigh_l' if k > 0 else 'thigh_r': 1.0}, 0.002)
# col roule de la chemise (couvre le raccord du cou)
def tube(nom, anneaux, m, poids, n=40):
    vs = []; fs = []
    for z, rx, ry, cy in anneaux:
        for i in range(n):
            a = 2 * math.pi * i / n; vs.append(V((rx * math.sin(a), cy - ry * math.cos(a), z)))
    for j in range(len(anneaux) - 1):
        for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = objet(nom, vs, fs, [m], poids=poids)
    for p in o.data.polygons: p.use_smooth = True
    return o
cy = 0.014
tube('Col_roule', [(1.462, 0.100, 0.092, cy), (1.486, 0.076, 0.078, cy), (1.498, 0.069, 0.073, cy), (1.510, 0.074, 0.078, cy), (1.522, 0.067, 0.071, cy),
                   (1.534, 0.072, 0.076, cy), (1.548, 0.065, 0.069, cy), (1.557, 0.068, 0.072, cy), (1.553, 0.060, 0.064, cy)], BLANC, {'neck_01': 0.7, 'spine_05': 0.3})
# col montant ouvert de la veste : dehors noir, dedans rouge, galon or
def col_veste():
    n = 48; vs = []; fs = []; idx = []
    prof = []
    for i in range(n + 1):
        t = i / n; a = math.radians(32 + t * 296)        # 0 = devant ; on laisse le devant ouvert
        bout = min(1, min(t, 1 - t) / 0.16)              # pointes du col, plus basses aux extremites
        h = 0.052 + 0.050 * bout ** 0.5
        pts = []
        for f, r in ((0.0, 0.092), (0.55, 0.098), (0.92, 0.114), (1.0, 0.120)):
            rr = r + 0.014 * (1 - bout) * f
            pts.append(V((rr * math.sin(a), cy + 0.004 - rr * 0.96 * math.cos(a), 1.462 + h * f)))
        prof.append(pts)
    for i in range(n + 1): vs += prof[i]
    for i in range(n):
        for j in range(3):
            q = i * 4 + j; fs.append((q, q + 4, q + 5, q + 1)); idx.append(2 if j == 2 else 0)
    o = objet('Col_veste', vs, fs, [NOIR, ROUGE, OR], idx)
    md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.007; md.offset = 0; md.material_offset = 1; md.material_offset_rim = 2
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
    for p in o.data.polygons: p.use_smooth = True
    lier(o, {'spine_05': 0.75, 'neck_01': 0.25})
col_veste()
# embleme de la chemise et boutons de la veste
def devant_y(noms, x, z):
    ys = [v.co.y for n in noms for v in bpy.data.objects[n].data.vertices if abs(v.co.z - z) < 0.02 and abs(v.co.x - x) < 0.02]
    return min(ys) if ys else surface(z, x) - 0.02
ye = devant_y(['Chemise'], 0, 1.355)
disque('Embleme', (0, ye - 0.006, 1.355), 0.022, 4, 0.006, OR, {'spine_05': 1.0}, math.pi / 2)
for k in (1, -1):
    for z in (1.23, 1.29):
        x = k * (ouverture(z) + 0.05)
        disque(f'Bouton{k}_{int(z*100)}', (x, devant_y(['Veste'], x, z) - 0.006, z), 0.009, 8, 0.006, OR, {'spine_03': 1.0})

# ---------------------------------------------------------------- bottes et epaulettes : reprises du modele habille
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
m0 = hab.data.materials[0]
tex = next(n for n in m0.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)).image
W, Hh = tex.size; px = np.empty(W * Hh * 4, dtype=np.float32); tex.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
uv = hab.data.uv_layers.active.data
def teinte(p):
    q = sum((uv[l].uv for l in p.loop_indices), mathutils.Vector((0, 0))) / p.loop_total
    return px[int(min(max(q.y, 0), .9999) * Hh), int(min(max(q.x, 0), .9999) * W), :3]
def extraire(nom, garder, cible):
    o = hab.copy(); o.data = hab.data.copy(); o.name = nom; sc.collection.objects.link(o)
    ok = [garder(p, p.center) for p in hab.data.polygons]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not ok[f.index]], context='FACES')
    vus = set(); petits = []
    for f in bm.faces:
        if f in vus: continue
        pile = [f]; vus.add(f); ile = []
        while pile:
            g = pile.pop(); ile.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in vus: vus.add(h); pile.append(h)
        if len(ile) < 150: petits += ile
    bmesh.ops.delete(bm, geom=petits, context='FACES'); bm.to_mesh(o.data); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, cible / max(1, len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier=md.name)
    return o
bottes = extraire('Bottes', lambda p, x: x.z < zc + 0.49 and abs(x.x) < 0.40, 8000)
bpy.data.objects.remove(hab)
for g in corps.vertex_groups: bottes.vertex_groups.new(name=g.name)
bpy.ops.object.select_all(action='DESELECT'); bottes.select_set(True); bpy.context.view_layer.objects.active = bottes
md = bottes.modifiers.new('t', 'DATA_TRANSFER'); md.object = corps; md.use_vert_data = True; md.data_types_verts = {'VGROUP_WEIGHTS'}
md.vert_mapping = 'POLYINTERP_NEAREST'; md.layers_vgroup_select_src = 'ALL'; md.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.modifier_apply(modifier=md.name)
mo = bottes.modifiers.new('a', 'ARMATURE'); mo.object = arm; bottes.parent = arm
def actif(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
for n in ('Veste', 'Chemise', 'Manches'):
    actif(bpy.data.objects[n]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=10); bpy.ops.object.mode_set(mode='OBJECT')
def coller(o, porteur):
    # poids du point le plus proche du vetement, identiques pour toute la piece (elle reste rigide)
    src = bpy.data.objects[porteur]; c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
    v = min(src.data.vertices, key=lambda v: (v.co - c).length_squared)
    o.vertex_groups.clear()
    for g in v.groups:
        o.vertex_groups.new(name=src.vertex_groups[g.group].name).add(range(len(o.data.vertices)), g.weight, 'REPLACE')
for o in list(sc.objects):
    if o.name.startswith('Bouton'):
        c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
        ok, p, nor, _ = bpy.data.objects['Veste'].closest_point_on_mesh(c)
        for v in o.data.vertices: v.co += V((p.x - c.x, p.y - c.y - 0.003, p.z - c.z))
        coller(o, 'Veste')
    elif o.name == 'Embleme': coller(o, 'Chemise')
    elif o.name.startswith('Boucle_sangle'): coller(o, 'Sangles')
    elif o.name.startswith('Boucle'): coller(o, 'Ceinture')

# ---------------------------------------------------------------- corps : ne garder que ce qui se voit (tete, cou, doigts)
bpy.data.objects.remove(base)
bm = bmesh.new(); bm.from_mesh(corps.data); tete = bm.faces.layers.bool.get('est_tete')
def cache(f):
    c = f.calc_center_median()
    if tete and f[tete]: return False
    if abs(c.x) > 0.645: return False      # la main entiere reste : gant et doigts = un seul maillage
    return not (c.z > 1.50 and abs(c.x) < 0.10)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if cache(f)], context='FACES'); bm.to_mesh(corps.data); bm.free()
corps.data.materials.append(GANT); ig = len(corps.data.materials) - 1
for p in corps.data.polygons:
    if 0.645 < abs(p.center.x) < 0.755: p.material_index = ig      # mitaine peinte sur la main
for o in sc.objects:
    if o.type == 'MESH' and o.parent is None: o.parent = arm
tri = sum(len(p.vertices) - 2 for o in sc.objects if o.type == 'MESH' for p in o.data.polygons)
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
