"""MAP-Mountain -- greybox de test C2b (Docs/Architecture/Zones_C2b_Plan.svg).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read())
(Re)cree /Game/Maps/Test/L_C2b_Greybox de zero puis la verifie (sol, marches, obstacles).
Coordonnees = pixels du schema SVG ; z en metres.
"""
import math
import random
import unreal

MAP = '/Game/Maps/Test/L_C2b_Greybox'
S = 22.0       # cm par pixel du schema
R_MIN = 300.0

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAL = unreal.EditorAssetLibrary
V = unreal.Vector


def rot(pitch=0.0, yaw=0.0):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


def P(px, py, z):
    """pixel du schema -> monde (haut du schema = +X, droite = +Y)."""
    return ((825 - py) * S, (px - 150) * S, z * 100.0)


# ---------------------------------------------------------------- trace des chemins
# (px, py, z) ; z None = interpole selon la distance. width en cm, r = rayon du palier
def path(name, width, pts, rooms=None):
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    known = [i for i, p in enumerate(pts) if p[2] is not None]
    z = [p[2] for p in pts]
    for i, j in zip(known, known[1:]):
        for k in range(i + 1, j):
            z[k] = pts[i][2] + (pts[j][2] - pts[i][2]) * (d[k] - d[i]) / (d[j] - d[i])
    rooms = rooms or {}
    nodes = [(P(p[0], p[1], z[i]), rooms.get(i, width / 2.0)) for i, p in enumerate(pts)]
    return {'name': name, 'width': width, 'nodes': nodes}


PATHS = [
    path('Pres', 700, [(150, 825, 0), (245, 808, None), (340, 790, 8)], {0: 900}),
    path('Gorge', 500, [(340, 790, 8), (400, 737, None), (345, 690, None), (300, 660, None), (330, 630, 13),
                        (430, 597, None), (460, 578, None), (390, 545, None), (435, 505, None), (500, 475, 22)],
         {3: 600}),
    path('Gorge_Niche', 450, [(330, 630, 13), (215, 600, 13)], {1: 500}),
    path('Ravin_Descente', 550, [(500, 475, 22), (570, 505, None), (650, 468, None), (750, 415, 10)]),
    path('Ravin_Fond', 800, [(750, 415, 10), (655, 390, 10), (505, 400, 10), (420, 402, 10)], {3: 700}),
    # echelle de 2 x 6 m : deux pans raides separes par un palier
    path('Echelle', 450, [(750, 415, 10), (825, 376, 16), (765, 335, 22)]),
    path('Rive_Haute', 600, [(765, 335, 22), (700, 310, 22), (600, 340, 22), (505, 335, 22)], {3: 570}),
    path('Corniches', 450, [(505, 335, 22), (420, 340, None), (390, 300, None), (300, 305, None),
                            (215, 262, None), (250, 215, None), (340, 165, None), (440, 190, 40)],
         {0: 570, 7: 700}),
    path('Carriere', 650, [(440, 190, 40), (530, 235, None), (600, 160, None), (690, 200, None),
                           (770, 265, None), (830, 275, None), (880, 200, None), (860, 110, None), (745, 60, 60)],
         {0: 700, 2: 600, 4: 600, 8: 1000}),
    None,
]
# Alpha part de la carriere : hauteur reprise du noeud (880,200)
_car = PATHS[8]['nodes'][6][0][2]
PATHS[9] = path('Alpha', 600, [(880, 200, _car / 100), (960, 205, _car / 100), (1045, 268, _car / 100)], {2: 1600})

# chute volontaire : niche 5 m sous la corniche, retour par une rampe
_corn = PATHS[7]['nodes'][5][0][2] / 100
_bas = PATHS[7]['nodes'][3][0][2] / 100
PATHS.append(path('Niche_Chute', 500, [(196, 207, _corn - 5), (130, 235, _corn - 5)], {1: 500}))
PATHS.append(path('Niche_Retour', 400, [(130, 235, _corn - 5), (160, 305, None), (235, 340, None), (300, 305, _bas)]))

# longue approche a plat avant l'ascension (retour Nico 24/12)
PATHS.append(path('Prairie', 900, [(150, 1250, 0), (420, 1240, 0), (600, 1150, 0), (520, 1040, 0), (300, 1080, 0),
                                   (130, 1000, 0), (250, 900, 0), (150, 825, 0)],
                  {0: 900, 3: 1300, 5: 900, 7: 900}))
PATHS.append(path('Prairie_Niche', 500, [(600, 1150, 0), (760, 1125, 0)], {1: 700}))
PATHS.append(path('Grotte_Boss', 700, [(745, 60, 60), (745, -150, 60)], {0: 1000, 1: 1800}))
PATHS.append(path('Balcon', 500, [(440, 190, 40), (505, 277, 40)], {1: 300}))   # station haute de R2


# ---------------------------------------------------------------- outils de geometrie
def mat(n):
    return unreal.load_asset('/Game/Art/Ground/' + n)


HERBE = mat('MI_Ground_Herbe')
PIERRE = mat('MI_Ground_Pierre') or HERBE
TERRE = mat('MI_Ground_TerreChemin') or PIERRE
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder')
COUNT = {}


def mesh(folder, m, loc, scale, r=None, material=None, hidden=False, collide=True):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), r or rot())
    c = a.static_mesh_component
    c.set_static_mesh(m)
    a.set_actor_scale3d(V(*scale))
    if material:
        c.set_material(0, material)
    c.set_collision_profile_name('BlockAll' if collide else 'NoCollision')
    if hidden:
        a.set_actor_hidden_in_game(True)
    COUNT[folder] = COUNT.get(folder, 0) + 1
    a.set_actor_label('%s_%03d' % (folder.split('/')[-1], COUNT[folder]))
    a.set_folder_path(folder)
    return a


def text(label, loc, size=120.0, yaw=180.0):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, V(*loc), rot(0, yaw))
    c = a.text_render
    c.set_text(label)
    c.set_editor_property('world_size', size)
    c.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_CENTER)
    a.set_folder_path('Reperes')
    a.set_actor_label('Txt_' + label[:30])
    return a


def ground_mat(z):
    return HERBE if z < 400 else (TERRE if z < 1600 else PIERRE)


def trimmed(pa):
    """segments (debut, fin) entre les bords des paliers."""
    out = []
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
        ta, tb = min(ra, h * 0.4), min(rb, h * 0.4)
        out.append(((a[0] + ux * ta, a[1] + uy * ta, a[2]), (b[0] - ux * tb, b[1] - uy * tb, b[2]), ux, uy))
    return out


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1.0, dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy), a[2] + t * (b[2] - a[2])


HOLES = []  # (point, ux, uy, demi-largeur) : ouvertures vers ponts et chute


def blocked(p):
    """vrai si un muret a ce point boucherait un passage."""
    for pa in PATHS:
        for a, b, ux, uy in trimmed(pa):
            d, z = seg_dist(p, a, b)
            if d < pa['width'] / 2.0 - 5 and abs(p[2] - z) < 350:
                return True
        for n, r in pa['nodes']:
            if math.hypot(p[0] - n[0], p[1] - n[1]) < r - 5 and abs(p[2] - n[2]) < 350:
                return True
    for q, ux, uy, hw in HOLES:
        rx, ry = p[0] - q[0], p[1] - q[1]
        if abs(-rx * uy + ry * ux) < hw and abs(rx * ux + ry * uy) < 260 and abs(p[2] - q[2]) < 350:
            return True
    return False


def wall(a, b):
    """muret visible 1 m + barriere invisible 6 m le long de a -> b (bord exterieur)."""
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    if h < 20:
        return
    n = max(1, int(math.ceil(h / 180.0)))
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    pitch = math.degrees(math.atan2(b[2] - a[2], h))
    ln = math.sqrt(h * h + (b[2] - a[2]) ** 2) / n + 15
    for i in range(n):
        t = (i + 0.5) / n
        p = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
        if blocked(p):
            continue
        mesh('Greybox/Murs', CUBE, (p[0], p[1], p[2] + 25), (ln / 100, 0.4, 1.5), rot(pitch, yaw), PIERRE)
        top = 600.0
        for lo, hi in (MONTE, NACELLE):   # la barriere s'arrete sous une passerelle qui passe au-dessus
            d, z = seg_dist(p, lo, hi)
            if d < 320 and 0 < z - p[2] < 700:
                top = min(top, z - p[2] - 90)
        if top > 140:
            mesh('Greybox/Barrieres', CUBE, (p[0], p[1], p[2] + (100 + top) / 2), (ln / 100, 0.2, (top - 100) / 100),
                 rot(pitch, yaw), hidden=True)


# ---------------------------------------------------------------- raccourcis (definis avant les murs : trous)
def gap(na, nb, width):
    """na, nb = (point, rayon) ; renvoie les bords des deux paliers face a face."""
    (a, ra), (b, rb) = na, nb
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
    ea = (a[0] + ux * (ra - 20), a[1] + uy * (ra - 20), a[2])
    eb = (b[0] - ux * (rb - 20), b[1] - uy * (rb - 20), b[2])
    HOLES.append((ea, ux, uy, width / 2.0))
    HOLES.append((eb, ux, uy, width / 2.0))
    return ea, eb


def node(pa, i):
    return PATHS[pa]['nodes'][i]


PONT = gap(node(1, 9), node(6, 3), 500)                       # tete du pont basse -> haute
# monte-charge : plateforme de 4 m a l'aplomb, entre le balcon (haut) et la rive haute (bas)
PUITS = P(505, 300, 0)
MONTE = ((PUITS[0], PUITS[1], 2200.0), (PUITS[0], PUITS[1], 4000.0))
HOLES.append(((PUITS[0] - 210, PUITS[1], 2200.0), 1.0, 0.0, 200))
HOLES.append(((PUITS[0] + 210, PUITS[1], 4000.0), 1.0, 0.0, 200))
NACELLE = gap(node(12, 3), node(8, 8), 450)                   # clairiere de la prairie -> parvis
# chute volontaire : ouverture dans le muret de la corniche, cote niche
_v, _n = node(7, 5), node(10, 0)
_h = math.hypot(_n[0][0] - _v[0][0], _n[0][1] - _v[0][1])
_ux, _uy = (_n[0][0] - _v[0][0]) / _h, (_n[0][1] - _v[0][1]) / _h
HOLES.append(((_v[0][0] + _ux * _v[1], _v[0][1] + _uy * _v[1], _v[0][2]), _ux, _uy, 200))

# ---------------------------------------------------------------- carte
if not les.new_level(MAP):
    les.load_level(MAP)
    for a in list(eas.get_all_level_actors()):
        if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
            eas.destroy_actor(a)
world = ues.get_editor_world()
world.get_world_settings().set_editor_property(
    'default_game_mode', EAL.load_blueprint_class('/Game/Core/BP_SoM_GameMode'))

# fond (ravin / vide) : rien ne tombe hors de la carte
mesh('Greybox/Fond', CUBE, (5000, 9800, -450), (320, 280, 1), material=PIERRE)
mesh('Greybox/Fond', CUBE, (-5400, 6500, -55), (108, 190, 1), material=HERBE)   # plaine de l'approche

SLOPES = {}
for pa in PATHS:
    w = pa['width']
    folder = 'Greybox/' + pa['name']
    for n, r in pa['nodes']:
        mesh(folder, CYL, (n[0], n[1], n[2] - 50), (r / 50, r / 50, 1.0), material=ground_mat(n[2]))
    for a, b, ux, uy in trimmed(pa):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        pitch = math.atan2(b[2] - a[2], h)
        ln = math.hypot(h, b[2] - a[2]) + 40
        yaw = math.degrees(math.atan2(uy, ux))
        c = ((a[0] + b[0]) / 2 + ux * math.sin(pitch) * 50, (a[1] + b[1]) / 2 + uy * math.sin(pitch) * 50,
             (a[2] + b[2]) / 2 - math.cos(pitch) * 50 - 1)
        mesh(folder, CUBE, c, (ln / 100, w / 100, 1.0), rot(math.degrees(pitch), yaw), ground_mat(c[2]))
        SLOPES[pa['name']] = max(SLOPES.get(pa['name'], 0), round(abs(math.degrees(pitch)), 1))
        for side in (-1, 1):
            off = side * (w / 2.0 + 20)
            wall((a[0] - uy * off, a[1] + ux * off, a[2]), (b[0] - uy * off, b[1] + ux * off, b[2]))
    for n, r in pa['nodes']:
        k = max(10, int(2 * math.pi * r / 170))
        ring = [(n[0] + (r + 20) * math.cos(2 * math.pi * i / k), n[1] + (r + 20) * math.sin(2 * math.pi * i / k), n[2])
                for i in range(k + 1)]
        for a, b in zip(ring, ring[1:]):
            wall(a, b)


# ---------------------------------------------------------------- gameplay
def bp(path_, loc, label, folder, r=None):
    a = eas.spawn_actor_from_class(EAL.load_blueprint_class(path_), V(*loc), r or rot())
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def shortcut(label, sid, loc, yaw, size, closed_loc, closed_pitch, opened_h, opened_off, opened_pitch,
             action, keep=True):
    a = bp('/Game/Systems/World/BP_Shortcut_Door', loc, label, 'Gameplay/Raccourcis', rot(0, yaw))
    for k, v in (('ShortcutID', sid), ('bOpenFromFront', True), ('OpenedHeight', opened_h),
                 ('OpenedOffset', V(*opened_off)), ('OpenedRotation', rot(opened_pitch, 0)),
                 ('bKeepCollisionWhenOpen', keep), ('OpenDuration', 3.0),
                 ('ActionText', unreal.Text(action))):
        a.set_editor_property(k, v)
    # chaque ecriture relance la construction : reprendre le composant a chaque fois
    for k, v in (('relative_scale3d', V(size[0] / 100, size[1] / 100, size[2] / 100)),
                 ('relative_location', V(*closed_loc)), ('relative_rotation', rot(closed_pitch, 0))):
        a.get_editor_property('DoorMesh').set_editor_property(k, v)
    return a


def ramp(label, sid, low, high, width, action, grille=True):
    """passerelle qui se deploie depuis le haut ; grille en bas, ouvrable depuis la passerelle."""
    h = math.hypot(high[0] - low[0], high[1] - low[1])
    d = high[2] - low[2]
    ln = math.hypot(h, d)
    yaw = math.degrees(math.atan2(high[1] - low[1], high[0] - low[0]))
    # fermee : pan vertical au bord haut (4 m au-dessus du sol), le reste pend dans le vide ;
    # pont horizontal : pan dresse au bord bas, visible depuis le cote F1
    closed = (0, 0, 400 - ln / 2) if d > 1 else (-h, 0, ln / 2 - 50)
    shortcut(label, sid, high, yaw, (ln + 40, width, 30), closed, 90.0,
             -d / 2 - 16 - 150, (-h / 2, 0, 0), math.degrees(math.atan2(d, h)), action)
    if grille:
        shortcut(label + '_Grille', sid + '_Grille', low, yaw, (20, width + 40, 350), (0, 0, 175), 0.0,
                 420, (0, 0, 0), 0.0, 'Ouvrir', keep=False)


ramp('R1_PontLevis', 'Shortcut_C2b_Pont', PONT[0], PONT[1], 500, 'Abaisser', grille=False)


def lift(label, sid, top, bottom, speed, action, locked):
    h = math.hypot(bottom[0] - top[0], bottom[1] - top[1])
    yaw = math.degrees(math.atan2(bottom[1] - top[1], bottom[0] - top[0])) if h > 1 else 0.0
    a = bp('/Game/Systems/World/BP_Shortcut_Lift', top, label, 'Gameplay/Raccourcis', rot(0, yaw))
    for k, v in (('TravelOffset', V(h, 0, bottom[2] - top[2])), ('TravelSpeed', speed), ('ShortcutID', sid),
                 ('ActionText', unreal.Text(action)), ('LockedMessage', unreal.Text(locked))):
        a.set_editor_property(k, v)
    a.get_editor_property('DoorMesh').set_material(0, TERRE)
    return a


lift('R2_MonteCharge', 'Shortcut_C2b_MonteCharge', MONTE[1], MONTE[0], 300.0, 'Actionner',
     "Le monte-charge se commande d'en haut.")
_lo, _hi = NACELLE
_h = math.hypot(_hi[0] - _lo[0], _hi[1] - _lo[1])
_ux, _uy = (_hi[0] - _lo[0]) / _h, (_hi[1] - _lo[1]) / _h
NAC_BAS = (_lo[0] + _ux * 210, _lo[1] + _uy * 210, _lo[2])
NAC_HAUT = (_hi[0] - _ux * 210, _hi[1] - _uy * 210, _hi[2])
lift('R3_Nacelle', 'Shortcut_C2b_Telepherique', NAC_HAUT, NAC_BAS, 2200.0, 'Lancer',
     "La nacelle est retenue en haut de la montagne.")


def poutre(folder, a, b, ep):
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    ln = math.hypot(h, b[2] - a[2])
    mesh(folder, CUBE, tuple((a[k] + b[k]) / 2 for k in range(3)), (ln / 100, ep / 100, ep / 100),
         rot(math.degrees(math.atan2(b[2] - a[2], h)), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))),
         TERRE, collide=False)


# cable de la nacelle et montants (decor)
poutre('Reperes/Cable', (NAC_BAS[0], NAC_BAS[1], NAC_BAS[2] + 500), (NAC_HAUT[0], NAC_HAUT[1], NAC_HAUT[2] + 500), 14)
for q in (NAC_BAS, NAC_HAUT):
    for cote in (-1, 1):
        x, y = q[0] - _uy * 260 * cote, q[1] + _ux * 260 * cote
        poutre('Reperes/Cable', (x, y, q[2]), (x + 1, y, q[2] + 520), 30)
    poutre('Reperes/Cable', (q[0] - _uy * 260, q[1] + _ux * 260, q[2] + 510),
           (q[0] + _uy * 260, q[1] - _ux * 260, q[2] + 510), 30)
for dx in (-260, 260):
    for dy in (-230, 230):
        poutre('Reperes/Cable', (PUITS[0] + dx, PUITS[1] + dy, 2200.0), (PUITS[0] + dx + 1, PUITS[1] + dy, 4400.0), 30)

f1 = P(150, 1250, 0)
ps = eas.spawn_actor_from_class(unreal.PlayerStart, V(f1[0] - 450, f1[1], 100), rot(0, 30))
ps.set_folder_path('Gameplay')
fo = bp('/Game/Systems/Save/BP_Fountain_Actor', (f1[0] + 200, f1[1] - 500, 0), 'F1_C2b', 'Gameplay')
for c in fo.get_components_by_class(unreal.ActorComponent):
    if 'FountainComponent' in c.get_class().get_name():
        c.set_editor_property('FountainID', 'Fountain_C2b_Depart')


LAPYN = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Lapyn'
SPORG = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Sporgnon'
DARD = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Dardelle'
# (libelle = mob prevu au plan, classe provisoire, pixel, noeud de reference (chemin, i), decalage, niveau)
MOBS = [
    ('Lapyn', LAPYN, (12, 1), (0, -150), 4), ('Lapyn', LAPYN, (12, 1), (0, 200), 4),
    ('Lapyn', LAPYN, (12, 3), (-500, -400), 4), ('Lapyn', LAPYN, (12, 3), (-300, 500), 4),
    ('Lapyn', LAPYN, (12, 3), (500, 0), 4),
    ('Dardelle', DARD, (12, 3), (300, -600), 4), ('Dardelle', DARD, (12, 3), (100, 600), 4),
    ('Dardelle', DARD, (12, 5), (200, 0), 4), ('Lapyn', LAPYN, (12, 5), (-200, 250), 4),
    ('Lapyn', LAPYN, (12, 6), (0, 0), 4),
    ('Lapyn', LAPYN, (0, 1), (-150, 100), 4), ('Lapyn', LAPYN, (0, 1), (150, -100), 4),
    ('Loup', LAPYN, (0, 2), (100, 0), 4),
    ('Blob', SPORG, (1, 1), (0, 0), 4), ('Blob', SPORG, (1, 2), (60, 60), 4),
    ('Loup', LAPYN, (1, 3), (-250, 200), 5), ('Loup', LAPYN, (1, 3), (250, 0), 5), ('Loup', LAPYN, (1, 3), (0, -300), 5),
    ('Blob', SPORG, (1, 8), (0, 0), 5),
    ('Blob', SPORG, (4, 1), (0, 150), 4), ('Blob', SPORG, (4, 2), (0, -150), 5),
    ('Loup', LAPYN, (7, 2), (0, 0), 5), ('Loup', LAPYN, (7, 4), (0, 0), 5),
    ('Loup', LAPYN, (7, 6), (0, 0), 5),
    ('Taupe', SPORG, (8, 1), (0, 0), 5), ('Taupe', SPORG, (8, 2), (200, 200), 5), ('Taupe', SPORG, (8, 3), (0, 0), 6),
    ('Loup', LAPYN, (8, 4), (-200, 0), 6), ('Loup', LAPYN, (8, 4), (200, 100), 6), ('Taupe', SPORG, (8, 7), (0, 0), 6),
    ('Alpha', LAPYN, (9, 2), (0, 0), 8),   # GrandLapyn n'apparait pas ici (deja vaincu dans la save ?)
]
for i, (name, cls, (pi, ni), off, lvl) in enumerate(MOBS):
    n = node(pi, ni)[0]
    a = bp('/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint', (n[0] + off[0], n[1] + off[1], n[2] + 120),
           'Spawn_PH_%s_%02d' % (name, i), 'Gameplay/Mobs', rot(0, 180))
    a.set_editor_property('EnemyClass', EAL.load_blueprint_class(cls))
    a.set_editor_property('EnemyLevel', lvl)

# modeles des nouveaux mobs (figes, sans collision) a cote de chaque groupe provisoire
vus = set()
for name, cls, (pi, ni), off, lvl in MOBS:
    base = {'Alpha': 'Loup'}.get(name, name)
    if base not in ('Loup', 'Blob', 'Taupe') or (base, pi, ni) in vus:
        continue
    vus.add((base, pi, ni))
    n, r = node(pi, ni)
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(n[0] + 80, n[1] + r - 90, n[2]), rot(0, 180))
    c = a.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset('/Game/Art/Mobs/%s/SK_%s' % (base, base)))
    c.set_collision_profile_name('NoCollision')
    if name == 'Alpha':
        a.set_actor_scale3d(V(1.8, 1.8, 1.8))
    a.set_folder_path('Reperes/FutursMobs')
    a.set_actor_label('Futur_%s_%d_%d' % (base, pi, ni))
    text(name.upper(), (n[0] + 80, n[1] + r - 90, n[2] + 220), 45)

n = node(14, 1)[0]
a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, V(n[0] + 500, n[1], n[2]), rot(0, 90))
a.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset('/Game/Art/Mobs/Boss2/SK_Boss2'))
a.skeletal_mesh_component.set_collision_profile_name('NoCollision')
a.set_folder_path('Reperes/FutursMobs')
a.set_actor_label('Futur_Boss2')

# decor : prairie boisee au sol, ascension a flanc de falaise
rnd = random.Random(2412)


def prop(folder, name, loc, height, collide=False):
    m = unreal.load_asset('/Game/Art/Props/SM_Prop_' + name)
    bb = m.get_bounding_box()
    k = height / max(1.0, bb.max.z - bb.min.z)
    return mesh(folder, m, loc, (k, k, k), rot(0, rnd.uniform(0, 360)), collide=collide)


def clear_of_paths(x, y, margin):
    for pa in PATHS:
        for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
            if seg_dist((x, y), a, b)[0] < pa['width'] / 2.0 + margin:
                return False
        for n, r in pa['nodes']:
            if math.hypot(x - n[0], y - n[1]) < r + margin:
                return False
    for lo, hi in (PONT, MONTE, NACELLE):
        if seg_dist((x, y), lo, hi)[0] < 250 + margin:
            return False
    return True


DECOR = [('ArbreVivantA', 750), ('ArbreVivantB', 650), ('RocheGrosse', 380), ('RocheMoyenne', 220),
         ('BuissonA', 140), ('BuissonB', 130), ('ArbreMortA', 600), ('RocheMousse', 260)]
ROCS = [unreal.load_asset('/Game/Art/Greybox/SM_Greybox_Falaise_' + k) for k in 'AB']   # Outils/mesh_falaise.py


def rocher(folder, x, y, bas, haut, long_, prof, yaw):
    """module de falaise etire a une boite (longueur, profondeur, hauteur)."""
    m = ROCS[rnd.randrange(len(ROCS))]
    bb = m.get_bounding_box()
    k = (long_ / 1000.0, prof / 500.0, (haut - bas) / (bb.max.z - bb.min.z))
    mesh(folder, m, (x, y, bas - bb.min.z * k[2]), k, rot(0, yaw + (180 if rnd.random() < 0.5 else 0)),
         collide=False)


def libre(x, y, marge, bas, haut):
    """aucun passage (chemin, salle, passerelle) a moins de marge dont le sol tombe dans [bas, haut]."""
    for pa in PATHS:
        for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
            d, z = seg_dist((x, y), a, b)
            if d < pa['width'] / 2.0 + marge and bas - 250 < z < haut + 50:
                return False
        for n, r in pa['nodes']:
            if math.hypot(x - n[0], y - n[1]) < r + marge and bas - 250 < n[2] < haut + 50:
                return False
    for lo, hi in (PONT, MONTE, NACELLE):
        d, z = seg_dist((x, y), lo, hi)
        vertical = math.hypot(hi[0] - lo[0], hi[1] - lo[1]) < 1
        if d < 250 + marge and (bas < hi[2] + 50 and haut > lo[2] - 250 if vertical else bas - 250 < z < haut + 50):
            return False
    return True


def paroi(x, y, bas, haut, long_, prof, yaw):
    """empile des rochers de 14 m au plus ; saute les tranches qui generaient un passage."""
    n = max(1, int(math.ceil((haut - bas) / 1400.0)))
    pas = (haut - bas) / n
    for k in range(n):
        z0, z1 = bas + k * pas - (200 if k else 0), bas + (k + 1) * pas
        if libre(x, y, prof * 0.45, z0, z1):
            rocher('Decor/Falaises', x, y, z0, z1, long_, prof, yaw + rnd.uniform(-4, 4))


for pa in PATHS:
    w = pa['width']
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
        if max(a[2], b[2]) < 150:            # prairie : vegetation de part et d'autre
            for i in range(int(h / 420) + 1):
                for side in (-1, 1):
                    t = min(1.0, (i * 420 + rnd.uniform(0, 300)) / h)
                    off = side * (w / 2.0 + rnd.uniform(350, 900))
                    x, y = a[0] + ux * h * t - uy * off, a[1] + uy * h * t + ux * off
                    if clear_of_paths(x, y, 280):
                        name, height = DECOR[rnd.randrange(len(DECOR))]
                        prop('Decor/Props', name, (x, y, -10), height * rnd.uniform(0.8, 1.3))
            continue
        # cote montagne = normale qui regarde vers le nord (+X) ; chemin nord-sud : vers l'exterieur
        nx, ny = -uy, ux
        if abs(nx) > 0.35:
            montagne = 1 if nx > 0 else -1
        else:
            montagne = 1 if ny * ((a[1] + b[1]) / 2 - 9800) > 0 else -1
        yaw = math.degrees(math.atan2(uy, ux))
        for i in range(int(h / 600) + 1):
            t = min(1.0, (i * 600 + 300) / h)
            z = a[2] + (b[2] - a[2]) * t
            cx, cy = a[0] + ux * h * t, a[1] + uy * h * t
            for side in (-1, 1):
                prof = rnd.uniform(500, 700)
                off = side * (w / 2.0 + prof * 0.5 + 40)
                x, y = cx + nx * off, cy + ny * off
                if side == montagne:         # paroi qui domine le chemin
                    haut = z + rnd.uniform(900, 1700)
                    paroi(x, y, -400, haut, 850, prof, yaw)
                    if rnd.random() < 0.25 and libre(x, y, 300, haut - 200, haut + 600):
                        prop('Decor/Props', 'ArbreMortA', (x, y, haut - 120), rnd.uniform(350, 550))
                elif z > 300:                # cote vide : la falaise continue sous le chemin
                    paroi(x, y, -400, z - 60, 850, prof, yaw)

# parois de la grotte autour de l'arene du boss et fond du parvis
n, r = node(14, 1)
for i in range(22):
    ang = 2 * math.pi * i / 22
    x, y = n[0] + (r + 420) * math.cos(ang), n[1] + (r + 420) * math.sin(ang)
    paroi(x, y, -400, n[2] + rnd.uniform(1400, 2000), 900, 650, math.degrees(ang) + 90)

# rochers de couvert dans les grandes salles (cassent la vue et la ligne droite)
for (pi, ni), offs in (((12, 3), ((700, 350), (600, -600))), ((12, 5), ((-450, -300),)),
                       ((9, 2), ((-800, 700), (-600, -800)))):
    n = node(pi, ni)[0]
    for dx, dy in offs:
        prop('Decor/Couvert', 'RocheGrosse', (n[0] + dx, n[1] + dy, n[2] - 10), 320, collide=True)

# coffres et reperes provisoires
for label, (pi, ni) in (('OBJET (prairie)', (13, 1)), ('COFFRE FOUET', (2, 1)), ('COFFRE EQUIPEMENT', (10, 1)), ('OBJET (cascade)', (4, 3))):
    n = node(pi, ni)[0]
    if pi == 13:
        n = (n[0], n[1] + 600, n[2])   # niche de la prairie : ouverte vers -Y
    mesh('Reperes', CUBE, (n[0], n[1] - 300, n[2] + 40), (0.8, 1.2, 0.8), material=TERRE)
    text(label, (n[0], n[1] - 300, n[2] + 150), 60)
g = node(14, 1)[0]
g = (g[0] + 900, g[1], g[2])       # porte au fond de l'arene
for dy in (-350, 350):
    mesh('Reperes', CUBE, (g[0] + 1000, g[1] + dy, g[2] + 350), (2, 2, 7), material=PIERRE)
mesh('Reperes', CUBE, (g[0] + 1000, g[1], g[2] + 750), (2, 10, 1.5), material=PIERRE)
lum = eas.spawn_actor_from_class(unreal.PointLight, V(g[0] + 900, g[1], g[2] + 450), rot())
lum.point_light_component.set_editor_property('intensity', 200000.0)
lum.point_light_component.set_editor_property('attenuation_radius', 4000.0)
lum.point_light_component.set_light_color(unreal.LinearColor(1.0, 0.6, 0.2))
lum.set_folder_path('Reperes')
for label, (pi, ni) in (('1. Derniers pres', (0, 1)), ('2. Gorge', (1, 1)), ('3. Ravin', (4, 1)),
                        ('levier R1', (6, 3)), ('4. Corniches', (7, 1)), ('chute', (7, 5)),
                        ('5. Carriere', (8, 1)), ('Alpha (manivelle + croc)', (9, 2)), ('6. Parvis', (8, 8)),
                        ('BOSS 2 (a creer)', (14, 1))):
    n = node(pi, ni)[0]
    text(label, (n[0], n[1], n[2] + 320))

# lumiere, ciel, navigation
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 8000), rot(-45, 35))
sun.light_component.set_editor_property('intensity', 2.5)
for cls in (unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog):
    a = eas.spawn_actor_from_class(cls, V(0, 0, 2000), rot())
    if cls is unreal.SkyLight:
        a.light_component.set_editor_property('real_time_capture', True)
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, V(5000, 9800, 3000), rot())
nav.set_actor_scale3d(V(160, 140, 40))
nav.set_actor_label('NavBounds_C2b')

les.save_current_level()


# ---------------------------------------------------------------- verification
def floor_z(x, y, z):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(x, y, z + 250), V(x, y, z - 400), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else hit.to_tuple()[4].z


PROBLEMS = []
for pa in PATHS:
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = int(d / 50) + 1
        ta, tb = min(ra, d * 0.4), min(rb, d * 0.4)
        prev = None
        for i in range(n + 1):
            s = d * i / n
            t = max(0.0, min(1.0, (s - ta) / (d - ta - tb)))
            x, y = a[0] + (b[0] - a[0]) * s / d, a[1] + (b[1] - a[1]) * s / d
            z = a[2] + (b[2] - a[2]) * t
            f = floor_z(x, y, z)
            if f is None or abs(f - z) > 80 or (prev is not None and abs(f - prev) > 46):
                PROBLEMS.append((pa['name'], 'sol', int(x), int(y), int(z), None if f is None else int(f)))
                break
            prev = f
        for i in range(n):
            pts = []
            for j in (i, i + 1):
                s = d * j / n
                t = max(0.0, min(1.0, (s - ta) / (d - ta - tb)))
                pts.append(V(a[0] + (b[0] - a[0]) * s / d, a[1] + (b[1] - a[1]) * s / d, a[2] + (b[2] - a[2]) * t + 150))
            hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
                world, pts[0], pts[1], 35, 90, 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
            if hit is not None and hit.to_tuple()[0]:
                who = hit.to_tuple()[9]
                PROBLEMS.append((pa['name'], 'bloque', int(pts[0].x), int(pts[0].y), who.get_actor_label() if who else '?'))
                break

length = 0.0
for i in (12, 0, 1, 3, 4, 5, 6, 7, 8, 14):
    for (a, _), (b, _) in zip(PATHS[i]['nodes'], PATHS[i]['nodes'][1:]):
        length += math.hypot(b[0] - a[0], b[1] - a[1])
POSES = {}
for a in eas.get_all_level_actors():
    if 'Shortcut' in a.get_class().get_name():
        c = a.get_editor_property('DoorMesh')
        POSES[a.get_actor_label()] = [str(c.get_editor_property(k).to_tuple()) for k in
                                      ('relative_location', 'relative_rotation', 'relative_scale3d')]
RESULT = {'poses': POSES, 'acteurs': COUNT, 'pentes_max': SLOPES, 'longueur_m': int(length / 100), 'fontaine': str(fo.get_actor_location()),
          'problemes': PROBLEMS}
