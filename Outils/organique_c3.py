"""MAP-Acte1 -- C3 "organique" : un seul terrain continu qui sert de sol (collision), grandes zones irregulieres,
cote decoupee, flanc du volcan. Remplace la methode blocs + rectangles de greybox_acte1 / habillage_acte1.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
(Re)cree /Game/Maps/Test/L_C3_Organique. Coordonnees : x vers l'est, y vers le nord, z, en metres.
"""
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HAB = open(PROJ + 'Outils/habillage_acte1.py', encoding='utf-8').read()
exec(HAB[:HAB.index('# ---------------------------------------------------------------- cartes')])
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder')
SPHERE = unreal.load_asset('/Engine/BasicShapes/Sphere')
MAP = '/Game/Maps/Test/L_C3_Organique'


def G(nom):
    return unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_' + nom)


# ---------------------------------------------------------------- trace
# zones : nom -> (z, contour)
ZONES = {
    '1 Ascenseur': (30, [(358, 34), (384, 22), (408, 30), (424, 58), (400, 66), (388, 80), (362, 72), (352, 52)]),
    '2 Champ de cendres (F)': (22, [(262, 72), (296, 56), (318, 70), (346, 66), (366, 96), (350, 112), (356, 132),
                                    (322, 148), (296, 138), (268, 146), (250, 118), (266, 100)]),
    '3 Foret brulee': (14, [(160, 128), (190, 108), (214, 122), (246, 108), (282, 144), (262, 162), (272, 188),
                            (236, 206), (212, 190), (182, 208), (156, 190), (146, 160), (166, 148)]),
    '4 Plage noire': (2, [(78, 184), (104, 172), (122, 196), (108, 222), (118, 258), (96, 282), (112, 308),
                          (134, 330), (112, 350), (86, 338), (66, 300), (78, 268), (62, 236), (80, 214)]),
    '5 Refuge': (14, [(156, 292), (182, 274), (206, 286), (236, 272), (266, 300), (246, 318), (256, 344),
                      (220, 356), (196, 340), (170, 352), (148, 326), (164, 310)]),
    '6 Grotte': (20, [(308, 166), (330, 152), (356, 160), (374, 186), (350, 196), (342, 214), (316, 204), (306, 184)]),
    '7 Porte du volcan': (26, [(298, 298), (330, 282), (350, 294), (384, 298), (392, 326), (368, 338), (362, 358),
                               (330, 348), (308, 350), (296, 324)]),
    '8 Sortie': (30, [(226, 378), (254, 364), (272, 376), (300, 366), (322, 394), (298, 402), (288, 422),
                      (256, 414), (232, 416), (220, 398)]),
}
# passages : nom -> (largeur, points (x, y, z))
PASSAGES = {
    'P12': (12, [(372, 60, 30), (352, 80, 27), (336, 92, 22)]),
    'P23': (18, [(272, 116, 22), (250, 132, 18), (236, 146, 14)]),
    'P34': (10, [(168, 176, 14), (138, 176, 9), (108, 196, 2)]),
    'P45': (10, [(112, 320, 2), (138, 334, 8), (172, 320, 14)]),
    'P57': (16, [(246, 316, 14), (274, 304, 20), (308, 316, 26)]),
    'P78': (11, [(326, 340, 26), (318, 368, 28), (290, 388, 30)]),
    'P26': (9, [(334, 130, 22), (340, 148, 21), (334, 170, 20)]),
    'R1': (6, [(214, 190, 14), (206, 232, 14), (200, 290, 14)]),
    'R2': (7, [(214, 346, 14), (222, 368, 22), (242, 390, 30)]),
    'Sortie': (10, [(262, 404, 30), (262, 446, 30)]),
}
LAVE = [(560, 262, 62), (430, 246, 34), (360, 254, 22), (290, 230, 14), (225, 244, 9), (170, 232, 5), (134, 250, 3)]
VOLCAN = (760.0, 240.0, 540.0, 270.0)        # x, y, rayon, hauteur


def seg(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / max(1e-6, dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy), t


def poly_sd(px, py, pts):
    """distance signee au contour (< 0 dedans)."""
    d, dedans = 1e9, False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        d = min(d, seg(px, py, a, b)[0])
        if (a[1] > py) != (b[1] > py) and px < a[0] + (py - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            dedans = not dedans
    return -d if dedans else d


def bords_poly(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


BOITES = {k: bords_poly(v[1]) for k, v in ZONES.items()}


def jouable(px, py):
    """(distance signee a l'aire jouable, z du sol)."""
    # deformation du point : contours irreguliers
    wx = px + (bruit(px / 14.0, py / 14.0) - 0.5) * 7.0
    wy = py + (bruit(px / 14.0 + 31, py / 14.0 + 57) - 0.5) * 7.0
    d, sw, sz = 1e9, 0.0, 0.0
    pw, pz, pf = 0.0, 0.0, 0.0
    for nom, (z, pts) in ZONES.items():
        x0, x1, y0, y1 = BOITES[nom]
        loin = math.hypot(max(x0 - wx, 0, wx - x1), max(y0 - wy, 0, wy - y1))
        if loin > 30 and loin > d:
            continue
        s = poly_sd(wx, wy, pts)
        d = min(d, s)
        k = 1.0 / (max(s, 0.0) + 2.0) ** 4
        sw, sz = sw + k, sz + z * k
    for nom, (larg, pts) in PASSAGES.items():
        for a, b in zip(pts, pts[1:]):
            q, t = seg(wx, wy, a, b)
            s = q - larg / 2.0
            d = min(d, s)
            if s < 9:
                f = 1.0 - doux(max(s, 0.0) / 9.0)
                k = f / (max(q, 0.5)) ** 2
                pw, pz, pf = pw + k, pz + (a[2] + (b[2] - a[2]) * t) * k, max(pf, f)
    z = sz / sw if sw else 20.0
    if pw:
        z += (pz / pw - z) * pf
    return d, z


def lave(px, py):
    """(distance signee au bord de la coulee, z de la surface)."""
    best = (1e9, 0.0)
    for a, b in zip(LAVE, LAVE[1:]):
        q, t = seg(px, py, a, b)
        larg = 9.0 + 7.0 * bruit(px / 23.0, py / 23.0)
        if q - larg < best[0]:
            best = (q - larg, a[2] + (b[2] - a[2]) * t)
    return best


def cote(y):
    return 58.0 + (bruit(y / 45.0, 3.0) - 0.5) * 44 + (bruit(y / 13.0, 9.0) - 0.5) * 12 - 14 * doux((y - 380) / 80.0)


def pont(px, py):
    return any(seg(px, py, a, b)[0] < 4.0 for a, b in zip(PASSAGES['R1'][1], PASSAGES['R1'][1][1:]))


def champ(x, y):
    """(hauteur du terrain, distance signee jouable)."""
    d, z = jouable(x, y)
    dl, zl = lave(x, y)
    if dl < 0 and not pont(x, y):
        d = max(d, -dl)                        # la coulee n'est pas praticable
    v = VOLCAN[3] * max(0.0, 1.0 - math.hypot(x - VOLCAN[0], y - VOLCAN[1]) / VOLCAN[2]) ** 1.5
    sol = z + (bruit(x / 9.0, y / 9.0) - 0.5) * 0.7
    if d > 0:
        paroi = 5.0 + 9.0 * bruit(x / 37.0, y / 37.0)
        h = sol + paroi * doux((d - 0.5) / 8.0) + (bruit(x / 6.0, y / 6.0) - 0.5) * 4.0 * doux((d - 2) / 8.0)
        pays = max(v, 8 + max(0.0, x - 150) * 0.08) + (bruit(x / 70.0, y / 70.0) - 0.4) * 22
        h += (pays - h) * doux((d - 12) / 45.0)
        h += max(0.0, v - h) * doux((d - 6) / 30.0)
    else:
        h = sol
    ouest = cote(y) - x                        # > 0 : au-dela de la cote
    if ouest > -6 and d > 0.5:
        h += (-7.0 - h) * doux((ouest + 6) / 10.0) * doux((d - 0.5) / 3.0)
    if dl < 2 and not pont(x, y):
        h += (min(h, zl - 1.8) - h) * doux((2 - dl) / 4.0)
    return h, d


def axe(mini, fin_dense, maxi, pas=2.0, large=9.0):
    out, v = [], mini
    while v < maxi:
        out.append(v)
        v += pas if v < fin_dense else large
    return out + [maxi]


# ---------------------------------------------------------------- carte
if not EAL.does_asset_exist(MAP):
    assert les.new_level(MAP)
else:
    les.load_level(MAP)
    for a in list(eas.get_all_level_actors()):
        if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
            eas.destroy_actor(a)
world = ues.get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode',
                                               EAL.load_blueprint_class('/Game/Core/BP_SoM_GameMode'))

sol_mat = terrain_mi('Terrain_C3_Org', 'Cendre', 'Basalte')
MEL.set_material_instance_scalar_parameter_value(sol_mat, 'TileSol', 1150.0)
EAL.save_loaded_asset(sol_mat)
peaux(terrain_mi('Peau_Basalte', 'Basalte', 'Basalte', (1.2, 1.1, 1.15)),
      terrain_mi('Peau_Brule', 'Basalte', 'Basalte', (0.6, 0.5, 0.45)))

XS, YS = axe(-20.0, 460.0, 900.0), axe(-90.0, 500.0, 620.0)
XS = [-20.0 + 2.0 * i for i in range(241)] + [464.0 + 4.0 * i for i in range(110)]
YS = [-90.0 + 2.0 * i for i in range(296)] + [509.0 + 9.0 * i for i in range(13)]
nx, ny = len(XS), len(YS)
H, D = [], []
for y in YS:
    lh, ld = [], []
    for x in XS:
        h, d = champ(x, y)
        lh.append(h)
        ld.append(d)
    H.append(lh)
    D.append(ld)
verts, tris, cols = [], [], []
for j in range(ny):
    for i in range(nx):
        verts.append(V(YS[j] * 100, XS[i] * 100, H[j][i] * 100))
        i0, i1, j0, j1 = max(0, i - 1), min(nx - 1, i + 1), max(0, j - 1), min(ny - 1, j + 1)
        pente = math.hypot((H[j][i1] - H[j][i0]) / (XS[i1] - XS[i0]), (H[j1][i] - H[j0][i]) / (YS[j1] - YS[j0]))
        cols.append(unreal.LinearColor(doux((pente - 0.55) / 0.45), 0, 0, 1))
for j in range(ny - 1):
    for i in range(nx - 1):
        a = j * nx + i
        b, c, d = a + 1, a + nx, a + nx + 1
        # X = nord (indice j), Y = est (indice i)
        tris.append(unreal.IntVector(a, b, c))
        tris.append(unreal.IntVector(b, d, c))
sm = fabrique('SM_C3_Organique', verts, tris, cols, sol_mat)
body = sm.get_editor_property('body_setup')
body.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
EAL.save_loaded_asset(sm)
t = poser(sm, 0, 0, 0, dossier='Terrain')
tc = t.static_mesh_component
tc.set_collision_profile_name('BlockAll')
tc.set_editor_property('can_ever_affect_navigation', True)


def U(x, y, z):
    return y * 100.0, x * 100.0, z * 100.0


def sol_z(x, y):
    return champ(x, y)[0]


def bloc(x, y, z, lx, ly, h, mat, yaw=0.0, pitch=0.0, dossier='Decor', collide=False, cache=False):
    """boite centree en (x, y, z) m ; lx est-ouest, ly nord-sud, h."""
    a = poser(CUBE, *U(x, y, z), (ly, lx, h), yaw, mat, dossier, pitch)
    c = a.static_mesh_component
    if collide:
        c.set_collision_profile_name('BlockAll')
    if cache:
        c.set_visibility(False)
        c.set_editor_property('cast_shadow', False)
    return a


# barrieres invisibles sur le contour exact de l'aire jouable (marching squares)
NB_BAR = 0
for j in range(ny - 1):
    for i in range(nx - 1):
        coins = [(XS[i], YS[j], D[j][i] - 0.6), (XS[i + 1], YS[j], D[j][i + 1] - 0.6),
                 (XS[i + 1], YS[j + 1], D[j + 1][i + 1] - 0.6), (XS[i], YS[j + 1], D[j + 1][i] - 0.6)]
        pts = []
        for (ax, ay, ad), (bx, by, bd) in zip(coins, coins[1:] + coins[:1]):
            if (ad < 0) != (bd < 0):
                k = ad / (ad - bd)
                pts.append((ax + (bx - ax) * k, ay + (by - ay) * k))
        for p, q in zip(pts[::2], pts[1::2]):
            ln = math.hypot(q[0] - p[0], q[1] - p[1])
            if ln < 0.15:
                continue
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            bloc(mx, my, jouable(mx, my)[1] + 3.0, ln + 0.3, 0.3, 11.0, None,
                 yaw=math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) - 90, dossier='Barrieres', collide=True,
                 cache=True)
            NB_BAR += 1

# mer, coulee de lave (ruban), cratere
bloc(-270, 260, -2.0, 660, 1100, 1.0, G('Mer'), dossier='Mer')
verts, tris = [], []
for k, (a, b) in enumerate(zip(LAVE, LAVE[1:])):
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 4))
    ux, uy = b[0] - a[0], b[1] - a[1]
    lg = math.hypot(ux, uy)
    for i in range(n + 1):
        t_ = i / n
        x, y, z = [a[m] + (b[m] - a[m]) * t_ for m in range(3)]
        larg = 10.0 + 7.0 * bruit(x / 23.0, y / 23.0)
        dep = len(verts)
        for s in (-1, 1):
            verts.append(V(*U(x - uy / lg * s * larg, y + ux / lg * s * larg, z - 0.6)))
        if i:
            p, q = dep - 2, dep
            for tri in ((p, q, p + 1), (p + 1, q, q + 1)):
                tris += [unreal.IntVector(*tri), unreal.IntVector(tri[0], tri[2], tri[1])]
poser(fabrique('SM_C3_Lave', verts, tris, [unreal.LinearColor(1, 1, 1, 1)] * len(verts), G('Lave')), 0, 0, 0,
      dossier='Decor', ombre=False)
poser(SPHERE, *U(VOLCAN[0], VOLCAN[1], VOLCAN[3] - 12), (55, 55, 24), 0, G('Lave'), 'Decor', ombre=False)

# ascenseur du village : cage adossee au flanc, a l'est de la zone de depart (visuel, anime a l'assemblage)
bois, fer = G('Bois'), unreal.load_asset('/Game/Art/Ground/MI_Peau_Basalte')
AX, AY, AZ = 414.0, 50.0, 30.0
for dx in (-3.2, 3.2):
    for dy in (-3.2, 3.2):
        bloc(AX + dx, AY + dy, AZ + 22, 0.6, 0.6, 44, bois)
bloc(AX, AY, AZ + 0.15, 6.4, 6.4, 0.3, bois)
for hz in (4.5, 16, 28, 40):
    for dx, dy, lx, ly in ((0, 3.2, 7, 0.4), (0, -3.2, 7, 0.4), (3.2, 0, 0.4, 7)):
        bloc(AX + dx, AY + dy, AZ + hz, lx, ly, 0.4, bois)
bloc(AX + 5.5, AY, AZ + 24, 3.0, 12.0, 52, fer)

# porte du domaine du volcan (fermee) au fond de la zone 7
PX, PY = 389.0, 318.0
pz = jouable(PX - 4, PY)[1]
for dy in (-7, 7):
    bloc(PX, PY + dy, pz + 7, 4, 4, 16, fer, collide=True)
bloc(PX, PY, pz + 15, 5, 19, 3, fer)
bloc(PX + 1, PY, pz + 6, 1.5, 10, 13, bois, collide=True)
prop('TorchePied', *U(PX - 3, PY - 5, pz), 240)
prop('TorchePied', *U(PX - 3, PY + 5, pz), 240)

# raccourcis : portes a barre
for nom, x, y, yaw, larg, z in (('C3_R1', 203.0, 262.0, 0.0, 6.0, None), ('C3_R2', 226.0, 374.0, 45.0, 7.0, None)):
    z = jouable(x, y)[1]
    a = eas.spawn_actor_from_class(EAL.load_blueprint_class('/Game/Systems/World/BP_Shortcut_Door'),
                                   V(*U(x, y, z - 0.4)), rot(0, yaw))
    a.set_actor_label(nom)
    a.set_folder_path('Gameplay')
    for k, v in (('ShortcutID', 'Shortcut_%s_Org' % nom), ('bOpenFromFront', True), ('OpenedHeight', 480.0),
                 ('bKeepCollisionWhenOpen', False), ('OpenDuration', 3.0), ('ActionText', unreal.Text('Ouvrir'))):
        a.set_editor_property(k, v)
    for k, v in (('relative_scale3d', V(0.4, larg + 2.0, 4.5)), ('relative_location', V(0, 0, 225))):
        a.get_editor_property('DoorMesh').set_editor_property(k, v)


def obstacle(x, y, rayon, haut=4.0):
    a = poser(CYL, *U(x, y, sol_z(x, y) + haut / 2 - 0.3), (rayon * 2, rayon * 2, haut), 0, None, 'Barrieres')
    a.static_mesh_component.set_collision_profile_name('BlockAll')
    a.static_mesh_component.set_visibility(False)
    a.static_mesh_component.set_editor_property('cast_shadow', False)


GARDE = [(384, 50), (306, 100), (214, 156), (96, 262), (206, 316), (340, 182), (338, 318), (268, 392)]


def libre(x, y, marge=6.0):
    if any(math.hypot(x - a, y - b) < marge for a, b in GARDE):
        return False
    return all(seg(x, y, a, b)[0] > larg / 2 for larg, pts in PASSAGES.values() for a, b in zip(pts, pts[1:]))


def disperse(noms, n, dmin, dmax, h0, h1, veg=False, graine=1, zone=None, rayon=None, boite=(40, 470, -40, 470)):
    """props entre dmin et dmax (m, signe) du bord jouable ; rayon : obstacle reel (fraction de la hauteur)."""
    random.seed(graine)
    poses = essais = 0
    while poses < n and essais < n * 90:
        essais += 1
        if zone:
            x0, x1, y0, y1 = BOITES[zone]
        else:
            x0, x1, y0, y1 = boite
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        h, d = champ(x, y)
        if not dmin <= d <= dmax or h < 0.5 or lave(x, y)[0] < 3 or (d < 0 and not libre(x, y)):
            continue
        haut = random.uniform(h0, h1)
        r_ = haut * (0.15 if veg else 0.7)
        bas = min(h, champ(x - r_, y)[0], champ(x + r_, y)[0], champ(x, y - r_)[0], champ(x, y + r_)[0])
        prop(random.choice(noms), *U(x, y, bas - (haut * 0.15 if d > 0 and not veg else 0.2)), haut * 100, veg=veg)
        if rayon and d < 1:
            obstacle(x, y, haut * rayon)
        poses += 1


# obstacles dans les zones : arbres brules, rochers
disperse(['ArbreMortA', 'ArbreMortB'], 34, -40, -3, 5, 9, True, 3, '3 Foret brulee', 0.07)
for k, zone in enumerate(('2 Champ de cendres (F)', '4 Plage noire', '5 Refuge', '7 Porte du volcan', '6 Grotte')):
    disperse(['RocheGrosse', 'RocheMoyenne'], 6, -40, -5, 1.5, 3.5, False, 20 + k, zone, 0.45)
    disperse(['Souche', 'AmasPierres'], 8, -40, -2, 0.5, 1.2, False, 30 + k, zone)
# parois et paysage
disperse(['RocheGrosse'], 220, 0.8, 7, 2.5, 7, False, 5)
disperse(['RocheMoyenne', 'AmasPierres'], 260, 0.3, 4, 0.8, 2.2, False, 6)
disperse(['ArbreMortA', 'ArbreMortB'], 130, 4, 45, 4, 9, True, 7)
disperse(['RocheGrosse'], 120, 10, 70, 4, 12, False, 8)


# ---------------------------------------------------------------- gameplay
def mobs(x, y, liste, niveau, note):
    for i, nom in enumerate(liste):
        a_ = 2 * math.pi * i / len(liste) + 0.6
        px, py = x + 8 * math.cos(a_), y + 8 * math.sin(a_)
        sp = eas.spawn_actor_from_class(EAL.load_blueprint_class(
            '/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint'), V(*U(px, py, sol_z(px, py) + 1.2)), rot(0, 180))
        sp.set_actor_label('Spawn_%s_%d_%d' % (nom, int(x), i))
        sp.set_folder_path('Gameplay/Mobs')
        sp.set_editor_property('EnemyClass',
                               EAL.load_blueprint_class('/Game/Characters/Enemies/Blueprints/BP_Enemy_' + nom))
        sp.set_editor_property('EnemyLevel', 1)


mobs(318, 112, ['Blob', 'Blob', 'Blob'], 14, 'chauves-souris')
mobs(196, 146, ['Loup', 'Loup', 'Taupe'], 15, 'lezard de braise')
mobs(238, 174, ['Loup', 'Taupe'], 15, 'lezard de braise')
mobs(94, 236, ['Blob', 'Blob', 'Loup'], 15, 'blob de lave')
mobs(98, 300, ['Blob', 'Blob'], 15, 'blob de lave')
mobs(228, 322, ['Loup', 'Loup'], 16, '')
mobs(340, 186, ['Taupe', 'Taupe'], 16, 'facultatif')
mobs(348, 316, ['Loup', 'Loup', 'Blob'], 17, '')
mobs(268, 392, ['Loup', 'Blob'], 17, '')

fz = sol_z(292, 92)
f = eas.spawn_actor_from_class(EAL.load_blueprint_class('/Game/Systems/Save/BP_Fountain_Actor'), V(*U(292, 92, fz)),
                               rot())
f.set_actor_label('F_C3')
f.set_folder_path('Gameplay')
for c in f.get_components_by_class(unreal.ActorComponent):
    if 'FountainComponent' in c.get_class().get_name():
        c.set_editor_property('FountainID', 'Fountain_C3_Organique')

ps = eas.spawn_actor_from_class(unreal.PlayerStart, V(*U(396, 50, sol_z(396, 50) + 1.2)), rot(0, -70))
ps.set_folder_path('Gameplay')
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, V(*U(230, 220, 20)), rot())
nav.set_actor_scale3d(V(260, 210, 30))
nav.set_folder_path('Nav')

# ciel : air charge de cendres
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 9000), rot(-42, 35))
sun.light_component.set_intensity(4.0)
sl = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 9000), rot())
sl.light_component.set_editor_property('real_time_capture', True)
sl.light_component.set_intensity(3.0)
atm = eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0), rot())
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0), rot())
c = fog.component
for k, v in (('fog_density', 0.022), ('fog_height_falloff', 0.02), ('fog_max_opacity', 0.9), ('start_distance', 3000.0),
             ('fog_inscattering_luminance', unreal.LinearColor(0.35, 0.2, 0.12, 1))):
    c.set_editor_property(k, v)
for a in (sun, sl, atm, fog):
    a.set_folder_path('Ciel')
les.save_current_level()

# ---------------------------------------------------------------- verification : sol continu et passages libres
world = ues.get_editor_world()
TROUS, BLOQUE, PENTES = [], [], {}
for nom, (larg, pts) in PASSAGES.items():
    for a, b in zip(pts, pts[1:]):
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.0) + 1
        prec = None
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            z = jouable(x, y)[1]
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                world, V(*U(x, y, z + 3)), V(*U(x, y, z - 4)), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
            if hit is None:
                TROUS.append((nom, int(x), int(y)))
                prec = None
                continue
            zz = hit.to_tuple()[4].z / 100.0
            if prec is not None:
                p = math.degrees(math.atan2(abs(zz - prec), math.hypot(b[0] - a[0], b[1] - a[1]) / n))
                PENTES[nom] = max(PENTES.get(nom, 0), round(p, 1))
            prec = zz
        for i in range(n // 2):
            p0, p1 = [(a[0] + (b[0] - a[0]) * k / (n // 2), a[1] + (b[1] - a[1]) * k / (n // 2)) for k in (i, i + 1)]
            hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
                world, V(*U(p0[0], p0[1], sol_z(*p0) + 1.6)), V(*U(p1[0], p1[1], sol_z(*p1) + 1.6)), 35, 90, 'Pawn',
                False, [], unreal.DrawDebugTrace.NONE, True)
            if hit is not None and hit.to_tuple()[0]:
                who = hit.to_tuple()[9]
                BLOQUE.append((nom, int(p0[0]), int(p0[1]), who.get_actor_label() if who else '?'))
                break

# apercus : vue d'ensemble sans brume, puis hauteur de heros
S = 'C:/Users/nmarc/AppData/Local/Temp/claude/s/573518678698/scratchpad'
rt = unreal.RenderingLibrary.create_render_target2d(world, 900, 700, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, V(*U(215, -130, 290)), rot(-42, 0))
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 70)
fl = unreal.EngineShowFlagsSetting()
fl.set_editor_property('show_flag_name', 'Fog')
fl.set_editor_property('enabled', False)
c.set_editor_property('show_flag_settings', [fl])
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, 'org_haut.png')
c.set_editor_property('show_flag_settings', [])
cap.set_actor_location_and_rotation(V(*U(262, 112, sol_z(262, 112) + 4)), rot(2, 68), False, False)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, 'org_sol.png')
eas.destroy_actor(cap)
RESULT = {'barrieres': NB_BAR, 'sommets': nx * ny, 'trous': TROUS[:8], 'nb_trous': len(TROUS), 'bloque': BLOQUE,
          'pentes_max': PENTES}
