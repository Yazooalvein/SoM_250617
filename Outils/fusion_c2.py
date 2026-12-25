"""MAP-Mountain -- fusion C2a + C2b dans /Game/Maps/L_C2_Region (les deux cartes sources ne changent pas).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
Relancable : la carte est repartie de L_C2a_VillageExit a chaque fois.
Etapes : copie de C2a ; tunnel en paliers depuis la sortie de la
Mante ; C2b genere par greybox_c2b.py decale de OFFSET ;
montagne et plaine regenerees autour du trace (le chemin est une corniche du flanc).
"""
import math
import unreal

SRC = '/Game/Maps/L_C2a_VillageExit'
DST = '/Game/Maps/L_C2_Region'
OUTILS = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Outils/'
Z0 = 600.0                               # C2b est un peu plus haut que C2a
OFFSET = (28750.0, 2070.0, Z0)          # le depart de C2b (local -9350, 0, 0) tombe en (19400, 2070, Z0)
LARG, HAUT = 600.0, 600.0                # tunnel

# (x, y, z sol, rayon du palier) : lacets sous la plaine, de la sortie de la Mante au pre de C2b
TUNNEL = [(12470, 2070, -3000, 300), (13700, 2070, -3000, 450), (13700, 4600, -2100, 450),
          (14900, 4600, -2100, 450), (14900, 2070, -1200, 450), (16100, 2070, -1200, 450),
          (16100, 4600, -300, 450), (17300, 4600, -300, 450), (17300, 2070, 600, 450), (18650, 2070, 600, 300)]

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAL = unreal.EditorAssetLibrary
V = unreal.Vector
assert not les.is_in_play_in_editor()


def rot(pitch=0.0, yaw=0.0):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


# ---------------------------------------------------------------- copie de C2a
les.load_level(SRC)
assert unreal.EditorLoadingAndSavingUtils.save_map(ues.get_editor_world(), DST)
les.load_level(DST)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
eas.destroy_actor(acts['Arene_Sortie_Fond'])

# ---------------------------------------------------------------- C2b
ns = {'unreal': unreal, 'MERGE': True, 'OFFSET': OFFSET}
exec(open(OUTILS + 'greybox_c2b.py', encoding='utf-8').read(), ns)
R = ns['RESULT']

# ---------------------------------------------------------------- montagne autour du trace
def sur_tunnel(x, y):
    """(distance a l'axe, z du sol du tunnel a cet endroit)."""
    best = (1e9, 0.0)
    for a, b in zip(TUNNEL, TUNNEL[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)
        if d < best[0]:
            best = (d, a[2] + t * (b[2] - a[2]))
    return best


def bruit(x, y):
    def r(ix, iy):
        n = (ix * 374761393 + iy * 668265263) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return (n & 0xffff) / 65535.0
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return ((r(ix, iy) * (1 - fx) + r(ix + 1, iy) * fx) * (1 - fy)
            + (r(ix, iy + 1) * (1 - fx) + r(ix + 1, iy + 1) * fx) * fy)


def doux(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# echantillons du trace (monde) : (x, y, z, demi-largeur libre)
TRACE = []


def echant(a, b, larg, montee=True):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    for i in range(int(d / 200) + 2):
        t = min(1.0, i * 200.0 / max(d, 1.0))
        x, y, z = [a[k] + (b[k] - a[k]) * t + OFFSET[k] for k in range(3)]
        TRACE.append((x, y, z, larg / 2.0 + 550, montee and x > OFFSET[0] - 300))


for pa in ns['PATHS']:
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        echant(a, b, pa['width'])
    for n_, r_ in pa['nodes']:
        TRACE.append((n_[0] + OFFSET[0], n_[1] + OFFSET[1], n_[2] + OFFSET[2], r_ + 550, n_[0] > -300))
for lo, hi in (ns['PONT'], ns['MONTE'], ns['NACELLE']):
    echant(lo, hi, 600, False)

SOMMETS = [(60000, 13000, 34000, 24000), (50000, -12000, 20000, 9000), (52000, 36000, 22000, 11000)]


def montagne(x, y):
    h = -600.0
    for cx, cy, r, top in SOMMETS:
        d = math.hypot(x - cx, y - cy) / r
        if d < 1:
            crete = 1 - abs(bruit(x / 6000, y / 6000) * 2 - 1)
            h = max(h, top * (1 - d) ** 1.35 * (0.7 + 0.45 * crete))
    plafond = 1e9
    for px, py, pz, c, montee in TRACE:
        dx, dy = x - px, y - py
        if abs(dx) > 9000 or abs(dy) > 9000:
            continue
        d = math.hypot(dx, dy)
        hors = max(0.0, d - c)
        plafond = min(plafond, pz - 120 + hors * 2.2)     # jamais dans le passage
        if montee:
            ux, uy = SOMMETS[0][0] - px, SOMMETS[0][1] - py
            amont = (dx * ux + dy * uy) / (math.hypot(ux, uy) * max(d, 1.0))
            monte = pz - 120 + min(hors * 1.5, 2200) - max(0.0, hors - 3000) * 0.7
            descend = pz - 500 - hors * 1.1
            k = doux(amont * 1.5 + 0.5)
            h = max(h, descend + (monte - descend) * k)
    h += (bruit(x / 1700, y / 1700) - 0.5) * 500
    return min(h, plafond)


MX, MY, PAS, NX, NY = 27500.0, -30000.0, 400.0, 160, 200
H = [[montagne(MX + i * PAS, MY + j * PAS) for i in range(NX + 1)] for j in range(NY + 1)]
# lisiere ouest sous la plaine
for j in range(NY + 1):
    for i in range(3):
        H[j][i] = min(H[j][i], Z0 - 200 - (2 - i) * 200)


def h_mesh(x, y):
    """hauteur de la maille (triangles) ; -inf hors emprise."""
    fx, fy = (x - MX) / PAS, (y - MY) / PAS
    i, j = int(math.floor(fx)), int(math.floor(fy))
    if not (0 <= i < NX and 0 <= j < NY):
        return -1e9
    u, v = fx - i, fy - j
    a, b, c, d = H[j][i], H[j][i + 1], H[j + 1][i], H[j + 1][i + 1]
    if u + v <= 1:
        return a + (b - a) * u + (c - a) * v
    return d + (c - d) * (1 - u) + (b - d) * (1 - v)


def fabrique(path, verts, tris, cols, mat):
    dm = unreal.DynamicMesh()
    buf = unreal.GeometryScriptSimpleMeshBuffers()
    buf.set_editor_property('vertices', verts)
    buf.set_editor_property('triangles', tris)
    buf.set_editor_property('uv0', [unreal.Vector2D(p.x / 400.0, p.y / 400.0) for p in verts])
    buf.set_editor_property('vertex_colors', cols)
    unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, buf)
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dm, path, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    sm = unreal.load_asset(path)
    sm.set_material(0, mat)
    EAL.save_asset(path, only_if_is_dirty=False)
    return sm


verts, tris, cols = [], [], []
for j in range(NY + 1):
    for i in range(NX + 1):
        x, y, z = MX + i * PAS, MY + j * PAS, H[j][i]
        verts.append(V(x, y, z))
        neige = doux((z - 16000 - 5000 * bruit(x / 2500, y / 2500)) / 2500)
        vert = 1 - doux((z - Z0 - 700 - 2500 * bruit(x / 4000, y / 4000)) / 1800)
        k = 0.8 + 0.4 * bruit(x / 1500, y / 1500)
        c = [r * (1 - vert) + g * vert for r, g in zip((0.13 * k, 0.105 * k, 0.085 * k), (0.06, 0.13, 0.03))]
        c = [v * (1 - neige) + 0.75 * neige for v in c]
        cols.append(unreal.LinearColor(c[0], c[1], c[2], 1))
for j in range(NY):
    for i in range(NX):
        a = j * (NX + 1) + i
        b, c, d = a + 1, a + NX + 1, a + NX + 2
        tris.append(unreal.IntVector(a, c, b))
        tris.append(unreal.IntVector(b, c, d))
m = acts['Montagne_Gnome']
m.set_actor_location(V(0, 0, 0), False, False)
m.static_mesh_component.set_static_mesh(
    fabrique('/Game/Art/Horizon/SM_Montagne_C2', verts, tris, cols, unreal.load_asset('/Game/Art/Horizon/M_Horizon')))

# ---------------------------------------------------------------- plaine : a niveau autour de C2b
NEW = '/Game/Art/Horizon/SM_Plaine_C2'
if EAL.does_asset_exist(NEW):
    EAL.delete_asset(NEW)
src = unreal.load_asset('/Game/Art/Horizon/SM_Plaine_Exterieur')
dm = unreal.DynamicMesh()
unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
    src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
DELTA = {}
for i in range(unreal.GeometryScript_MeshQueries.get_num_vertex_i_ds(dm)):
    res = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, i)
    p = res[0] if isinstance(res, tuple) else res
    z = p.z
    dx = max(17900 - p.x, p.x - 30000, 0.0)
    dy = max(-3000 - p.y, p.y - 21000, 0.0)
    k = doux(1 - math.hypot(dx, dy) / 6500)
    z = z + (Z0 - 12 - z) * k
    if p.x > 28000:
        z = min(z, max(h_mesh(p.x, p.y), Z0 - 12) - 150 if h_mesh(p.x, p.y) > Z0 else Z0 - 12)
        if h_mesh(p.x, p.y) > -1e8:
            z = min(z, max(h_mesh(p.x, p.y) - 150, -700))
    dt, zt = sur_tunnel(p.x, p.y)
    if dt < 750 and p.x > 12300 and zt - 150 < z < zt + HAUT + 150:
        z = zt - 200                          # le terrain (sans collision) ne traverse pas le tunnel
    DELTA[(int(round(p.x / 300.0)), int(round(p.y / 300.0)))] = z - p.z
    if z != p.z:
        unreal.GeometryScript_MeshEdits.set_vertex_position(dm, i, V(p.x, p.y, z), True)
unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
    dm, NEW, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
sm = unreal.load_asset(NEW)
sm.set_material(0, unreal.load_asset('/Game/Art/Ground/MI_Ground_Herbe'))
EAL.save_asset(NEW, only_if_is_dirty=False)
acts['Terrain_Plaine'].static_mesh_component.set_static_mesh(sm)

# decor de C2a : retire sous C2b / la montagne, repose ailleurs sur le nouveau relief
retires = 0
for a in eas.get_all_level_actors():
    if not a.actor_has_tag('PlaineDecor') or a.get_actor_label() in ('Terrain_Plaine', 'Montagne_Gnome', 'Brume_Horizon'):
        continue
    p = a.get_actor_location()
    if (16500 < p.x and -4000 < p.y < 24000) or sur_tunnel(p.x, p.y)[0] < 900 or h_mesh(p.x, p.y) > p.z - 100:
        eas.destroy_actor(a)
        retires += 1
        continue
    d = DELTA.get((int(round(p.x / 300.0)), int(round(p.y / 300.0))), 0.0)
    if abs(d) > 5:
        a.set_actor_location(V(p.x, p.y, p.z + d), False, False)

# controle : la montagne ne deborde jamais dans un passage
PERCE = 0
for pa in ns['PATHS']:
    w = pa['width']
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        for i in range(int(d / 100) + 1):
            t = i * 100.0 / d
            z = min(a[2], b[2]) if abs(b[2] - a[2]) < 1 else a[2] + (b[2] - a[2]) * max(0, min(1, t))
            for off in (-w / 2.0, 0, w / 2.0):
                x = a[0] + ux * d * t - uy * off + OFFSET[0]
                y = a[1] + uy * d * t + ux * off + OFFSET[1]
                if h_mesh(x, y) > z + OFFSET[2] + 60:
                    PERCE += 1

# ---------------------------------------------------------------- tunnel
PIERRE = unreal.load_asset('/Game/Art/Ground/MI_Ground_Pierre')
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder')
num = [0]


def mesh(m_, loc, scale, r=None, hidden=False, collide=True):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), r or rot())
    c = a.static_mesh_component
    c.set_static_mesh(m_)
    a.set_actor_scale3d(V(*scale))
    if m_ in (CUBE, CYL):
        c.set_material(0, PIERRE)
    c.set_collision_profile_name('BlockAll' if collide else 'NoCollision')
    num[0] += 1
    a.set_actor_label('Tunnel_%03d' % num[0])
    a.set_folder_path('Tunnel')
    return a


def paroi_t(a, b):
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    if h < 20:
        return
    n = max(1, int(math.ceil(h / 150.0)))
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    pitch = math.degrees(math.atan2(b[2] - a[2], h))
    ln = math.sqrt(h * h + (b[2] - a[2]) ** 2) / n + 20
    for i in range(n):
        t = (i + 0.5) / n
        p = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
        # pas de mur en travers d'un passage (palier ou rampe voisine)
        bloque = False
        for c, d in zip(TUNNEL, TUNNEL[1:]):
            dx, dy = d[0] - c[0], d[1] - c[1]
            u = max(0.0, min(1.0, ((p[0] - c[0]) * dx + (p[1] - c[1]) * dy) / (dx * dx + dy * dy)))
            if math.hypot(p[0] - c[0] - u * dx, p[1] - c[1] - u * dy) < LARG / 2 - 5 \
                    and abs(c[2] + u * (d[2] - c[2]) - p[2]) < 300:
                bloque = True
        for q in TUNNEL[1:-1]:
            if math.hypot(p[0] - q[0], p[1] - q[1]) < q[3] - 5 and abs(p[2] - q[2]) < 300:
                bloque = True
        if not bloque:
            mesh(CUBE, (p[0], p[1], p[2] + HAUT / 2 - 40), (ln / 100, 0.6, (HAUT + 80) / 100), rot(pitch, yaw))


for i, (x, y, z, r) in enumerate(TUNNEL[1:-1], 1):
    mesh(CYL, (x, y, z - 50), (r / 50, r / 50, 1.0))
    mesh(CYL, (x, y, z + HAUT + 50), ((r + 60) / 50, (r + 60) / 50, 1.0))       # plafond
    k = int(2 * math.pi * r / 140)
    ring = [(x + (r + 30) * math.cos(2 * math.pi * j / k), y + (r + 30) * math.sin(2 * math.pi * j / k), z)
            for j in range(k + 1)]
    for a, b in zip(ring, ring[1:]):
        paroi_t(a, b)
    li = eas.spawn_actor_from_class(unreal.PointLight, V(x, y, z + HAUT - 120), rot())
    c = li.point_light_component
    c.set_editor_property('intensity', 30000.0)
    c.set_editor_property('attenuation_radius', 2200.0)
    c.set_light_color(unreal.LinearColor(1.0, 0.6, 0.25))
    li.set_folder_path('Tunnel')
    li.set_actor_label('Tunnel_Lumiere_%d' % i)
for a, b in zip(TUNNEL, TUNNEL[1:]):
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
    ta = 0.0 if a == TUNNEL[0] else min(a[3], h * 0.4)
    tb = 0.0 if b == TUNNEL[-1] else min(b[3], h * 0.4)
    p = (a[0] + ux * ta, a[1] + uy * ta, a[2])
    q = (b[0] - ux * tb, b[1] - uy * tb, b[2])
    hh = math.hypot(q[0] - p[0], q[1] - p[1])
    pitch = math.atan2(q[2] - p[2], hh)
    ln = math.hypot(hh, q[2] - p[2]) + 30
    yaw = math.degrees(math.atan2(uy, ux))
    cx = (p[0] + q[0]) / 2 + ux * math.sin(pitch) * 50
    cy = (p[1] + q[1]) / 2 + uy * math.sin(pitch) * 50
    cz = (p[2] + q[2]) / 2 - math.cos(pitch) * 50 - 1
    mesh(CUBE, (cx, cy, cz), (ln / 100, LARG / 100, 1.0), rot(math.degrees(pitch), yaw))
    for n_, e in ((a, p), (b, q)):          # raccords plats : pas de trou au bord des paliers
        d = math.hypot(e[0] - n_[0], e[1] - n_[1])
        if d > 5:
            mesh(CUBE, ((n_[0] + e[0]) / 2, (n_[1] + e[1]) / 2, n_[2] - 51.5),
                 ((d + 30) / 100, LARG / 100, 1.0), rot(0, yaw))
    if b != TUNNEL[-1]:                     # le dernier troncon debouche a l'air libre
        mesh(CUBE, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + HAUT + 52),
             (ln / 100, (LARG + 120) / 100, 1.0), rot(math.degrees(pitch), yaw))
    for side in (-1, 1):
        off = side * (LARG / 2.0 + 30)
        paroi_t((p[0] - uy * off, p[1] + ux * off, p[2]), (q[0] - uy * off, q[1] + ux * off, q[2]))

# eboulement a la sortie (hors passage)
for x, y, h, nom in ((18450, 1520, 420, 'RocheGrosse'), (18450, 2640, 360, 'RocheGrosse'), (18700, 2660, 180, 'RocheMoyenne'),
                     (18680, 1500, 140, 'AmasPierres')):
    sm = unreal.load_asset('/Game/Art/_V2/Props/SM_Prop_%s_V2' % nom)
    bb = sm.get_bounding_box()
    k = h / (bb.max.z - bb.min.z)
    mesh(sm, (x, y, Z0 - bb.min.z * k - 40), (k, k, k), rot(0, x % 360), collide=False)
FAL = [unreal.load_asset('/Game/Art/Greybox/SM_Greybox_Falaise_' + k) for k in 'AB']
for i, (x, y, haut, larg) in enumerate((
        (16500, 2070, 1900, 700), (17300, 1150, 1700, 1000), (18100, 3250, 1600, 900),
        (17850, 1280, 1300, 800), (18200, 2860, 1150, 800), (18450, 1420, 800, 600), (18450, 2720, 700, 600),
        (16650, 1100, 1500, 900))):
    sm = FAL[i % 2]
    bb = sm.get_bounding_box()
    sc = (larg / (bb.max.x - bb.min.x), larg * 0.8 / (bb.max.y - bb.min.y), haut / (bb.max.z - bb.min.z))
    mesh(sm, (x, y, 250 - bb.min.z * sc[2]), sc, rot(0, 17 * i), collide=False)
for label, loc, scale in (('NavBounds_Tunnel', (14800, 3300, -1100), (45, 20, 25)),):
    nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, V(*loc), rot())
    nav.set_actor_scale3d(V(*scale))
    nav.set_actor_label(label)
    nav.set_folder_path('Tunnel')

les.save_current_level()

# ---------------------------------------------------------------- verification du tunnel
world = ues.get_editor_world()
PB = []
for a, b in zip(TUNNEL, TUNNEL[1:]):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    ta = 0.0 if a == TUNNEL[0] else min(a[3], d * 0.4)
    tb = 0.0 if b == TUNNEL[-1] else min(b[3], d * 0.4)

    def z_at(s, a=a, b=b, ta=ta, tb=tb, d=d):
        return a[2] + (b[2] - a[2]) * max(0.0, min(1.0, (s - ta) / (d - ta - tb)))

    for i in range(int(d / 40) + 1):
        s = i * 40.0
        for off in (-220, 0, 220):
            x, y, z = a[0] + ux * s - uy * off, a[1] + uy * s + ux * off, z_at(s)
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                world, V(x, y, z + 200), V(x, y, z - 300), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
            f = None if hit is None else hit.to_tuple()[4].z
            if f is None or abs(f - z) > 90:
                PB.append(('sol', int(x), int(y), int(z), None if f is None else int(f)))
    n = int(d / 60)
    for i in range(n):
        p0 = V(a[0] + ux * d * i / n, a[1] + uy * d * i / n, z_at(d * i / n) + 150)
        p1 = V(a[0] + ux * d * (i + 1) / n, a[1] + uy * d * (i + 1) / n, z_at(d * (i + 1) / n) + 150)
        hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
            world, p0, p1, 35, 90, 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
        if hit is not None and hit.to_tuple()[0]:
            who = hit.to_tuple()[9]
            PB.append(('bloque', int(p0.x), int(p0.y), int(p0.z), who.get_actor_label() if who else '?'))
            break
RESULT = {'perce': PERCE, 'retires': retires, 'tunnel_acteurs': num[0], 'tunnel_problemes': PB[:15], 'tunnel_nb': len(PB),
          'c2b_trous': R['trous'], 'c2b_flottants': R['flottants'], 'c2b_problemes': R['problemes']}
