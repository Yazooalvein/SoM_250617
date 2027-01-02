# Retouche du dos de la tenue : cuir de la veste assombri, harnais en V, pans du bandeau.
# blender -b v2/Hero_tenue.blend -P fiche_dos.py -- sortie_dir     (l'original n'est pas reecrit)
import bpy, bmesh, sys, math, os, mathutils
import numpy as np
from mathutils.bvhtree import BVHTree
V = mathutils.Vector
out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
arm = bpy.data.objects['Armature']; corps = bpy.data.objects['SK_Hero']; veste = bpy.data.objects['Veste']


def arbre(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])


def base_tex(m):
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links):
            return n
    return None


# ---------------------------------------------------------------- rendus de controle (avant / apres)
def eclairer():
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (0.55, 0.55, 0.58, 1)
    for nom, e, rx, rz in (('s1', 2.6, 52, -35), ('s2', 1.0, 65, 120)):
        l = bpy.data.objects.new(nom, bpy.data.lights.new(nom, 'SUN')); l.data.energy = e
        l.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(l)


def voir(fichier, az, z, ech, taille, transparent):
    a = math.radians(az); d = V((math.sin(a), -math.cos(a), 0))
    cam.ortho_scale = ech; co.location = V((0, 0, z)) + d * 6; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = sc.render.resolution_y = taille
    sc.render.film_transparent = transparent
    sc.render.filepath = fichier; bpy.ops.render.render(write_still=True)


def a_plat():
    """Remplace chaque materiau par sa couleur de base emise (pour le juge) ; renvoie de quoi revenir."""
    anciens = []
    for m in [m for m in bpy.data.materials if m.use_nodes]:
        nt = m.node_tree
        sortie = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not sortie or not b or not sortie.inputs['Surface'].links:
            continue
        e = nt.nodes.new('ShaderNodeEmission')
        lien = b.inputs['Base Color'].links
        if lien:
            nt.links.new(lien[0].from_socket, e.inputs['Color'])
        else:
            e.inputs['Color'].default_value = b.inputs['Base Color'].default_value
        src = sortie.inputs['Surface'].links[0].from_socket
        nt.links.new(e.outputs['Emission'], sortie.inputs['Surface'])
        anciens.append((nt, sortie, src, e))
    return anciens


def planche(prefixe):
    for nom, az, z, ech in (('dos', 180, 0.92, 1.95), ('buste_dos', 180, 1.42, 0.85), ('buste_34', 135, 1.42, 0.85), ('face', 0, 0.92, 1.95)):
        voir(f'{out}/{prefixe}_{nom}.png', az, z, ech, 900, False)
    anciens = a_plat()
    for nom, az in (('face', 0), ('p090', 90), ('dos', 180), ('p270', 270)):
        voir(f'{out}/r_{prefixe}_{nom}.png', az, 0.91, 1.93, 1400, True)
    for nt, sortie, src, e in anciens:
        nt.links.new(src, sortie.inputs['Surface']); nt.nodes.remove(e)


sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
for o in [o for o in sc.objects if o.type in ('LIGHT', 'CAMERA')]:
    bpy.data.objects.remove(o)
eclairer()
cam = bpy.data.cameras.new('cq'); cam.type = 'ORTHO'; co = bpy.data.objects.new('cq', cam); sc.collection.objects.link(co); sc.camera = co
arm.hide_render = True
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
planche('avant')

# ---------------------------------------------------------------- 1. cuir de la veste : brun rouge -> noir chaud
for m in veste.data.materials:
    t = base_tex(m)
    im = t.image.copy(); t.image = im
    W, H = im.size; px = np.empty(W * H * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
    rgb = px[:, :3]; mx = rgb.max(1)
    # cuir = sombre ; les liseres rouges (plus clairs) et l'or restent
    k = np.clip((0.40 - mx) / 0.08, 0, 1)[:, None]
    lum = (rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))[:, None]
    noir = lum * np.array([0.88, 0.76, 0.72], dtype=np.float32) + 0.018
    px[:, :3] = rgb * (1 - k) + noir * k
    mn = rgb.min(1); eclat = (mx > 0.40) & ((mx - mn) < 0.28 * mx)
    px[eclat, :3] = np.array([0.075, 0.045, 0.040], dtype=np.float32); print('ECLATS', int(eclat.sum()))
    im.pixels.foreach_set(px.ravel()); im.pack(); print('CUIR part', round(float(k.mean()), 3))


def matiere(nom, rvb, rug):
    m = bpy.data.materials.new(nom); m.use_nodes = True; m.diffuse_color = (*rvb, 1)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rvb, 1); b.inputs['Roughness'].default_value = rug
    return m


def ruban(nom, points, largeurs, travers, mat, epaisseur=0.004, pli=0.0, bord=None):
    """Bande a 5 colonnes : pli = relief en long (tissu), bord = materiau des deux lisieres."""
    colonnes = (-0.5, -0.36, 0.0, 0.36, 0.5)
    sommets, faces = [], []
    for i, (p, l, t) in enumerate(zip(points, largeurs, travers)):
        for u in colonnes:
            creux = pli * (math.cos(u * 2 * math.pi) * 0.6 + 0.4 * math.sin(i * 0.55 + u * 5))
            sommets.append(p + t * (u * l) + V((0, creux, 0)))
    m = len(colonnes)
    for i in range(len(points) - 1):
        for j in range(m - 1):
            faces.append((m * i + j, m * i + j + 1, m * (i + 1) + j + 1, m * (i + 1) + j))
    me = bpy.data.meshes.new(nom); me.from_pydata(sommets, [], faces); me.update()
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); me.materials.append(mat)
    if bord:
        me.materials.append(bord)
        for p in me.polygons:
            p.material_index = 1 if p.index % (m - 1) in (0, m - 2) else 0
    if sum(p.normal.y for p in me.polygons) < 0:
        me.flip_normals()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = epaisseur; md.offset = 1
    bpy.ops.object.modifier_apply(modifier=md.name)
    return o


def dos_de(arbres, x, z, defaut):
    """Surface la plus en arriere (+Y) a la verticale du point (x, z)."""
    ys = []
    for a in arbres:
        h = a.ray_cast(V((x, 1.0, z)), V((0, -1, 0)))[0]
        if h is not None:
            ys.append(h.y)
    return max(ys) if ys else defaut


def lier(o, poids):
    o.vertex_groups.clear()
    groupes = {}
    for v in o.data.vertices:
        for n, w in poids(o.matrix_world @ v.co).items():
            if w > 0:
                if n not in groupes:
                    groupes[n] = o.vertex_groups.new(name=n)
                groupes[n].add([v.index], w, 'REPLACE')
    o.modifiers.new('a', 'ARMATURE').object = arm; o.parent = arm


# ---------------------------------------------------------------- 2. harnais en V
av = arbre(veste)
noms_veste = [g.name for g in veste.vertex_groups]
kd = mathutils.kdtree.KDTree(len(veste.data.vertices))
for v in veste.data.vertices:
    kd.insert(veste.matrix_world @ v.co, v.index)
kd.balance()
poids_veste = lambda p: {noms_veste[g.group]: g.weight for g in veste.data.vertices[kd.find(p)[1]].groups}
cuir_rouge = matiere('harnais', (0.115, 0.010, 0.008), 0.45)
cuir_bord = matiere('harnais_bord', (0.035, 0.007, 0.005), 0.5)
metal = matiere('boucle', (0.42, 0.27, 0.07), 0.35)
next(n for n in metal.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Metallic'].default_value = 0.8
bas, haut_z = 1.268, 1.485
N = 48


def sur_veste(o, jeu):
    """Pose chaque sommet sur la veste en gardant son relief."""
    ref = None
    moitie = len(o.data.vertices) // 2
    for v in o.data.vertices:
        s_ = dos_de([av], v.co.x, v.co.z, ref if ref is not None else v.co.y)
        ref = s_
        v.co.y = s_ + jeu + (0.005 if v.index >= moitie else 0)


def bloc(nom, x, z, lx, lz, mat):
    y = dos_de([av], x, z, 0.12)
    o = ruban(nom, [V((x, y, z - lz / 2)), V((x, y, z + lz / 2))], [lx, lx], [V((1, 0, 0))] * 2, mat, 0.006)
    for v in o.data.vertices:
        v.co.y = dos_de([av], v.co.x, v.co.z, y) + 0.008 + (0.006 if v.index >= len(o.data.vertices) // 2 else 0)
    lier(o, poids_veste)


for k, sfx in ((1, 'l'), (-1, 'r')):
    pts, y = [], 0.12
    for i in range(N + 1):
        t = i / N
        x = k * (-0.008 + 0.160 * t + 0.012 * math.sin(t * math.pi)); z = bas + (haut_z - bas) * t
        y = dos_de([av], x, z, y)
        pts.append(V((x, y, z)))
    axes = [(pts[min(i + 1, N)] - pts[max(i - 1, 0)]).normalized().cross(V((0, 1, 0))).normalized() for i in range(N + 1)]
    o = ruban('Harnais_' + sfx, pts, [0.032] * len(pts), axes, cuir_rouge, bord=cuir_bord)
    sur_veste(o, 0.003 if k > 0 else 0.0045)
    lier(o, poids_veste)
    for nb, (dx, dz, lx_, lz_) in enumerate(((0, 0.012, 0.036, 0.007), (0, -0.012, 0.036, 0.007), (0.0145, 0, 0.007, 0.030), (-0.0145, 0, 0.007, 0.030), (0, 0, 0.004, 0.026))):
        bloc('Boucle_%s%d' % (sfx, nb), k * 0.098 + dx, 1.384 + dz, lx_, lz_, metal)
bloc('Attache', 0.0, bas + 0.008, 0.044, 0.034, cuir_bord)

# ---------------------------------------------------------------- 3. bandeau : noeud et deux pans plisses
ac = arbre(corps)
rouge = matiere('bandeau', (0.30, 0.012, 0.010), 0.8)
rouge_ombre = matiere('bandeau_ombre', (0.17, 0.008, 0.007), 0.85)
Z0 = 1.712
noeud_y = dos_de([ac], 0.0, Z0, 0.11) + 0.006


def tete_poids(p):
    h = max(0.0, min(1.0, (p.z - 1.50) / 0.18))
    return {'head': h, 'spine_05': 1 - h}


bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=(0, noeud_y + 0.004, Z0))
n_ = bpy.context.active_object; n_.name = 'Noeud'; n_.scale = (0.024, 0.013, 0.017)
bpy.ops.object.transform_apply(location=True, scale=True); n_.data.materials.append(rouge); lier(n_, tete_poids)
for k, nom, z_fin, mat in ((1, 'Pan_l', 1.425, rouge), (-1, 'Pan_r', 1.500, rouge_ombre)):
    pts, y = [], noeud_y
    n = 30
    for i in range(n + 1):
        t = i / n
        z = Z0 + (z_fin - Z0) * t
        x = k * (0.008 + 0.050 * t ** 1.4) + 0.011 * math.sin(t * 6 + k) * t
        s_ = dos_de([ac, av], x, z, y)
        y = max(s_, y - 0.003)
        pts.append(V((x, y + 0.010 + 0.005 * math.sin(t * 8 + 2 * k) ** 2 * t, z)))
    l = [0.018 + 0.030 * math.sin(min(i / n * 1.2, 1) * math.pi / 2) - (0.030 * max(0, i / n - 0.8) / 0.2) for i in range(n + 1)]
    trav = [V((1, 0.45 * math.sin(i / n * 7 + k), 0)).normalized() for i in range(n + 1)]
    o = ruban(nom, pts, l, trav, mat, 0.0025, pli=0.005)
    for p_ in o.data.polygons:
        p_.use_smooth = True
    lier(o, tete_poids)

# ---------------------------------------------------------------- 4. finitions : manchettes, broderie, boucle, plaques
def objet(nom, sommets, faces, mat, ep):
    me = bpy.data.meshes.new(nom); me.from_pydata(sommets, [], faces); me.update()
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); me.materials.append(mat)
    if ep:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = ep; md.offset = 0
        bpy.ops.object.modifier_apply(modifier=md.name)
    return o


def poids_de(objs):
    pts = []
    for ob in objs:
        noms_ = [g.name for g in ob.vertex_groups]
        pts += [(ob.matrix_world @ v.co, {noms_[g.group]: g.weight for g in v.groups}) for v in ob.data.vertices]
    t = mathutils.kdtree.KDTree(len(pts))
    for i, (c_, _) in enumerate(pts):
        t.insert(c_, i)
    t.balance()
    return lambda p: pts[t.find(p)[1]][1]


tenue = bpy.data.objects['Tenue']; taille = bpy.data.objects['Taille']
toile = bpy.data.materials['toile']
bras = [tenue.matrix_world @ v.co for ob in (tenue,) for v in ob.data.vertices] + [veste.matrix_world @ v.co for v in veste.data.vertices]
pb = poids_de([tenue, veste])
for k, sfx in ((1, 'l'), (-1, 'r')):
    xs = [0.405 + 0.075 * i / 9 for i in range(10)]
    M = 40
    sommets = []
    for i, x in enumerate(xs):
        q = [p for p in bras if abs(p.x - k * x) < 0.012 and p.z > 1.2]
        cy_ = (min(p.y for p in q) + max(p.y for p in q)) / 2; cz_ = (min(p.z for p in q) + max(p.z for p in q)) / 2
        dist = sorted(math.hypot(p.y - cy_, p.z - cz_) for p in q)
        r_ = min(max(dist[int(len(dist) * 0.985)] + 0.002, 0.040), 0.064)
        for j in range(M):
            th = 2 * math.pi * j / M
            f = r_ * (1.05 + 0.035 * math.sin(i * 2.1 + 2 * math.sin(th * 2)) + 0.02 * math.sin(th * 9))
            sommets.append((k * x, cy_ + f * math.cos(th), cz_ + f * math.sin(th)))
    faces = [(M * i + j, M * i + (j + 1) % M, M * (i + 1) + (j + 1) % M, M * (i + 1) + j) for i in range(len(xs) - 1) for j in range(M)]
    o = objet('Manchette_' + sfx, sommets, faces, toile, 0.004)
    lier(o, pb)

# broderie fine au milieu de la bande de taille
at = arbre(taille)
pts = []
for i in range(25):
    z = 1.095 + 0.17 * i / 24
    h = at.ray_cast(V((0, -1.0, z)), V((0, 1, 0)))[0]
    pts.append(V((0, h.y - 0.002, z)))
o = ruban('Broderie_taille', pts, [0.007] * len(pts), [V((1, 0, 0))] * len(pts), bpy.data.materials['broderie'], 0.002)
for v in o.data.vertices:
    h = at.ray_cast(V((v.co.x, -1.0, v.co.z)), V((0, 1, 0)))[0]
    if h is not None:
        v.co.y = min(v.co.y, h.y - 0.0015)
lier(o, poids_de([taille]))

# boucle de ceinture : etoile doree a huit branches
an = arbre(tenue)
cz = 1.062
h = an.ray_cast(V((0, -1.0, cz)), V((0, 1, 0)))[0]
if h is not None:
    y = h.y - 0.008
    som = [(0, y - 0.008, cz)]
    for i in range(16):
        th = math.pi * i / 8; r_ = (0.042 if i % 4 == 0 else 0.033) if i % 2 == 0 else 0.017
        som.append((r_ * math.sin(th), y, cz + r_ * math.cos(th)))
    o = objet('Boucle_ceinture', som, [(0, 1 + (i + 1) % 16, 1 + i) for i in range(16)], metal, 0.005)
    lier(o, poids_de([tenue]))

# plaques blanches a l'arriere des mollets
blanc = matiere('plaque', (0.42, 0.40, 0.39), 0.3)
next(n_ for n_ in blanc.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED').inputs['Metallic'].default_value = 0.6
pt = poids_de([tenue])
co_t = [tenue.matrix_world @ v.co for v in tenue.data.vertices]
for k, sfx in ((1, 'l'), (-1, 'r')):
    som, n, m = [], 32, 19
    for i in range(n):
        t = i / (n - 1); z = 0.215 + 0.20 * t
        q = [p for p in co_t if abs(p.z - z) < 0.012 and p.x * k > 0.01]
        cx = (min(p.x for p in q) + max(p.x for p in q)) / 2
        l = 0.010 + 0.058 * math.sin(min(t * 1.35, 1) * math.pi / 2) - 0.008 * max(0, t - 0.75) / 0.25
        for j in range(m):
            u = j / (m - 1) - 0.5
            x = cx + u * l
            y = dos_de([an], x, z, max(p.y for p in q))
            z_ = z + (0.022 * (2 * u) ** 2 - 0.011) * t ** 3
            som.append((x, y + 0.006 + 0.005 * (1 - (2 * u) ** 2), z_))
    o = objet('Plaque_' + sfx, som, [(m * i + j, m * i + j + 1, m * (i + 1) + j + 1, m * (i + 1) + j) for i in range(n - 1) for j in range(m - 1)], blanc, 0.003)
    for p_ in o.data.polygons:
        p_.use_smooth = True
    lier(o, pt)

planche('apres')
bpy.ops.wm.save_as_mainfile(filepath=out + '/Hero_tenue.blend', copy=True)
print('DOS fini', out)
