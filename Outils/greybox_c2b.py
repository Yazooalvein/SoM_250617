"""MAP-Mountain -- greybox de test C2b (Docs/Architecture/Zones_C2b_Plan.svg).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read())
(Re)cree /Game/Maps/Test/L_C2b_Greybox de zero puis la verifie (sol, trous, marches, obstacles).
Fusion (Outils/fusion_c2.py) : executer avec MERGE=True et OFFSET=(x, y, z) dans les globales ; la carte
ouverte n'est pas videe, tout est decale de OFFSET, sans ciel, soleil ni PlayerStart, et sans sauvegarde.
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
MERGE = globals().get('MERGE', False)
OFFSET = globals().get('OFFSET', (0.0, 0.0, 0.0))


def W(x, y, z):
    """local -> monde."""
    return V(x + OFFSET[0], y + OFFSET[1], z + OFFSET[2])


def spawn(cls, loc, r=None):
    return eas.spawn_actor_from_class(cls, W(*loc), r or rot())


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
    a = spawn(unreal.StaticMeshActor, loc, r)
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
    a = spawn(unreal.TextRenderActor, loc, rot(0, yaw))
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

if MERGE:
    _e = node(12, 0)
    HOLES.append(((_e[0][0] - _e[1], _e[0][1], _e[0][2]), -1.0, 0.0, 280))

# ---------------------------------------------------------------- carte
if not MERGE:
    if not les.new_level(MAP):
        les.load_level(MAP)
        for a in list(eas.get_all_level_actors()):
            if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
                eas.destroy_actor(a)
world = ues.get_editor_world()
if not MERGE:
    world.get_world_settings().set_editor_property(
        'default_game_mode', EAL.load_blueprint_class('/Game/Core/BP_SoM_GameMode'))

# fond (ravin / vide) : rien ne tombe hors de la carte
_fond = mesh('Greybox/Fond', CUBE, (5000, 9800, -450), (320, 280, 1), material=PIERRE)
if MERGE:   # filet de securite invisible : la montagne fait le decor
    _fond.static_mesh_component.set_visibility(False)
mesh('Greybox/Fond', CUBE, (-5400, 6500, -55), (108, 190, 1), material=HERBE)   # plaine de l'approche

SLOPES = {}
for pa in PATHS:
    w = pa['width']
    folder = 'Greybox/' + pa['name']
    for n, r in pa['nodes']:
        mesh(folder, CYL, (n[0], n[1], n[2] - 50), (r / 50, r / 50, 1.0), material=ground_mat(n[2]))
    for (a, b, ux, uy), seg in zip(trimmed(pa), zip(pa['nodes'], pa['nodes'][1:])):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        pitch = math.atan2(b[2] - a[2], h)
        ln = math.hypot(h, b[2] - a[2]) + 40
        yaw = math.degrees(math.atan2(uy, ux))
        c = ((a[0] + b[0]) / 2 + ux * math.sin(pitch) * 50, (a[1] + b[1]) / 2 + uy * math.sin(pitch) * 50,
             (a[2] + b[2]) / 2 - math.cos(pitch) * 50 - 1)
        mesh(folder, CUBE, c, (ln / 100, w / 100, 1.0), rot(math.degrees(pitch), yaw), ground_mat(c[2]))
        for (n, r), e in zip(seg, (a, b)):      # sinon le bord rond du palier laisse deux trous
            d = math.hypot(e[0] - n[0], e[1] - n[1])
            if d > 5:
                mesh(folder, CUBE, ((n[0] + e[0]) / 2, (n[1] + e[1]) / 2, n[2] - 51.5),
                     ((d + 30) / 100, w / 100, 1.0), rot(0, yaw), ground_mat(n[2]))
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
    a = spawn(EAL.load_blueprint_class(path_), loc, r)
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
if not MERGE:
    spawn(unreal.PlayerStart, (f1[0] - 450, f1[1], 100), rot(0, 30)).set_folder_path('Gameplay')
fo = bp('/Game/Systems/Save/BP_Fountain_Actor', (f1[0] + 200, f1[1] - 500, 0), 'F1_C2b', 'Gameplay')
for c in fo.get_components_by_class(unreal.ActorComponent):
    if 'FountainComponent' in c.get_class().get_name():
        c.set_editor_property('FountainID', 'Fountain_C2b_Depart')


LAPYN = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Lapyn'
SPORG = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Sporgnon'
DARD = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Dardelle'
LOUP = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Loup'
BLOB = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Blob'
TAUPE = '/Game/Characters/Enemies/Blueprints/BP_Enemy_Taupe'
# (libelle, classe, pixel, noeud de reference (chemin, i), decalage, niveau)
MOBS = [
    ('Lapyn', LAPYN, (12, 1), (0, -150), 4), ('Lapyn', LAPYN, (12, 1), (0, 200), 4),
    ('Lapyn', LAPYN, (12, 3), (-500, -400), 4), ('Lapyn', LAPYN, (12, 3), (-300, 500), 4),
    ('Lapyn', LAPYN, (12, 3), (500, 0), 4),
    ('Dardelle', DARD, (12, 3), (300, -600), 4), ('Dardelle', DARD, (12, 3), (100, 600), 4),
    ('Dardelle', DARD, (12, 5), (200, 0), 4), ('Lapyn', LAPYN, (12, 5), (-200, 250), 4),
    ('Lapyn', LAPYN, (12, 6), (0, 0), 4),
    ('Lapyn', LAPYN, (0, 1), (-150, 100), 4), ('Lapyn', LAPYN, (0, 1), (150, -100), 4),
    ('Loup', LOUP, (0, 2), (100, 0), 4),
    ('Blob', BLOB, (1, 1), (0, 0), 4), ('Blob', BLOB, (1, 2), (60, 60), 4),
    ('Loup', LOUP, (1, 3), (-250, 200), 5), ('Loup', LOUP, (1, 3), (250, 0), 5), ('Loup', LOUP, (1, 3), (0, -300), 5),
    ('Blob', BLOB, (1, 8), (0, 0), 5),
    ('Blob', BLOB, (4, 1), (0, 150), 4), ('Blob', BLOB, (4, 2), (0, -150), 5),
    ('Loup', LOUP, (7, 2), (0, 0), 5), ('Loup', LOUP, (7, 4), (0, 0), 5),
    ('Loup', LOUP, (7, 6), (0, 0), 5),
    ('Taupe', TAUPE, (8, 1), (0, 0), 5), ('Taupe', TAUPE, (8, 2), (200, 200), 5), ('Taupe', TAUPE, (8, 3), (0, 0), 6),
    ('Loup', LOUP, (8, 4), (-200, 0), 6), ('Loup', LOUP, (8, 4), (200, 100), 6), ('Taupe', TAUPE, (8, 7), (0, 0), 6),
    ('Alpha', LOUP, (9, 2), (0, 0), 6),   # Loup alpha : jalon a part, un loup ordinaire en attendant
]
for i, (name, cls, (pi, ni), off, lvl) in enumerate(MOBS):
    n = node(pi, ni)[0]
    a = bp('/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint', (n[0] + off[0], n[1] + off[1], n[2] + 120),
           'Spawn_%s_%02d' % (name, i), 'Gameplay/Mobs', rot(0, 180))
    a.set_editor_property('EnemyClass', EAL.load_blueprint_class(cls))
    a.set_editor_property('EnemyLevel', lvl)

n = node(14, 1)[0]
a = spawn(unreal.SkeletalMeshActor, (n[0] + 500, n[1], n[2]), rot(0, 90))
a.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset('/Game/Art/Mobs/Boss2/SK_Boss2'))
a.skeletal_mesh_component.set_collision_profile_name('NoCollision')
a.set_folder_path('Reperes/FutursMobs')
a.set_actor_label('Futur_Boss2')

# decor : groupes accroches au sol (trace), aucun prop sans appui
rnd = random.Random(2412)
V2 = '/Game/Art/_V2/'
PROPS = []   # (acteur, z du sol)


def ground_z(x, y, z):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, W(x, y, z + 500), W(x, y, z - 600), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else hit.to_tuple()[4].z - OFFSET[2]


def prop(folder, name, x, y, z, height, collide=False, yaw=None, v2=None, sink=0.04):
    """pose le mesh sur le sol trouve sous (x, y) ; renvoie None s'il n'y a pas d'appui."""
    path = V2 + v2 if v2 else '/Game/Art/Props/SM_Prop_' + name
    m = unreal.load_asset(path)
    bb = m.get_bounding_box()
    k = height / max(1.0, bb.max.z - bb.min.z)
    zs = [ground_z(x + dx, y + dy, z) for dx, dy in ((0, 0), (50, 0), (-50, 0), (0, 50), (0, -50))]
    if any(v is None for v in zs) or max(zs) - min(zs) > 90:
        return None
    g = min(zs)
    a = mesh(folder, m, (x, y, g - bb.min.z * k - height * sink), (k, k, k),
             rot(0, rnd.uniform(0, 360) if yaw is None else yaw), collide=collide)
    PROPS.append((a, g))
    return a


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
    """empile des rochers de 14 m au plus ; s'arrete a la premiere tranche qui generait un passage
    (sinon les tranches du dessus flottent)."""
    n = max(1, int(math.ceil((haut - bas) / 1400.0)))
    pas = (haut - bas) / n
    for k in range(n):
        z0, z1 = bas + k * pas - (200 if k else 0), bas + (k + 1) * pas
        if not libre(x, y, prof * 0.45, z0, z1):
            break
        rocher('Decor/Falaises', x, y, z0, z1, long_, prof, yaw + rnd.uniform(-4, 4))


def petit(folder, x, y, z, n, rayon, choix):
    """petite vegetation ou gravats autour d'un element principal."""
    for _ in range(n):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(rayon * 0.5, rayon)
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        if clear_of_paths(px, py, 40):
            name, h = choix[rnd.randrange(len(choix))]
            prop(folder, name, px, py, z, h * rnd.uniform(0.8, 1.2))


HERBES = [('HerbeHaute', 70), ('Fougere', 80), ('Fleurs', 45), ('BuissonB', 110)]
GRAVATS = [('RocheMoyenne', 90), ('RocheMousse', 80), ('AmasPierres', 60)]


def bosquet(x, y):
    """prairie : un arbre ou un gros rocher, deux compagnons, de l'herbe au pied."""
    name, h = [('ArbreVivantA', 750), ('ArbreVivantB', 650), ('RocheGrosse', 300)][rnd.choice((0, 0, 1, 1, 2))]
    if not prop('Decor/Prairie', name, x, y, 0, h * rnd.uniform(0.85, 1.25)):
        return
    for _ in range(2):
        px, py = x + rnd.uniform(-330, 330), y + rnd.uniform(-330, 330)
        if clear_of_paths(px, py, 120):
            n2, h2 = [('BuissonA', 140), ('BuissonB', 120), ('RocheMoyenne', 130)][rnd.randrange(3)]
            prop('Decor/Prairie', n2, px, py, 0, h2 * rnd.uniform(0.8, 1.2))
    petit('Decor/Prairie', x, y, 0, 4, 300, HERBES)


POSES_BOSQUETS = []
for pa in PATHS:
    w = pa['width']
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
        if max(a[2], b[2]) < 150:            # prairie : bosquets espaces des deux cotes, bords herbus
            for i in range(int(h / 900) + 1):
                for side in (-1, 1):
                    t = min(1.0, (i * 900 + rnd.uniform(100, 500)) / h)
                    off = side * (w / 2.0 + rnd.uniform(380, 800))
                    x, y = a[0] + ux * h * t - uy * off, a[1] + uy * h * t + ux * off
                    if clear_of_paths(x, y, 330) and all(math.hypot(x - p, y - q) > 800 for p, q in POSES_BOSQUETS):
                        POSES_BOSQUETS.append((x, y))
                        bosquet(x, y)
                    edge = side * (w / 2.0 + 120)
                    ex, ey = a[0] + ux * h * t - uy * edge, a[1] + uy * h * t + ux * edge
                    if clear_of_paths(ex, ey, 60):
                        petit('Decor/Prairie', ex, ey, 0, 3, 130, HERBES)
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
                    paroi(x, y, -400, z + rnd.uniform(900, 1700), 850, prof, yaw)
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
        if prop('Decor/Couvert', 'RocheGrosse', n[0] + dx, n[1] + dy, n[2], 320, collide=True):
            petit('Decor/Couvert', n[0] + dx, n[1] + dy, n[2], 3, 260, GRAVATS)


def axes(n):
    """directions des chemins qui partent du noeud."""
    out = []
    for pa in PATHS:
        pts = [p for p, _ in pa['nodes']]
        for i, p in enumerate(pts):
            if math.hypot(p[0] - n[0], p[1] - n[1]) < 50 and abs(p[2] - n[2]) < 50:
                for j in (i - 1, i + 1):
                    if 0 <= j < len(pts):
                        out.append(math.atan2(pts[j][1] - n[1], pts[j][0] - n[0]))
    for lo, hi in (PONT, NACELLE, MONTE):
        for p, q in ((lo, hi), (hi, lo)):
            if math.hypot(p[0] - n[0], p[1] - n[1]) < 900 and abs(p[2] - n[2]) < 100:
                out.append(math.atan2(q[1] - n[1], q[0] - n[0]))
    return out


def bords(pi, ni, combien, retrait=170):
    """points en bord de palier, loin des arrivees de chemins."""
    n, r = node(pi, ni)
    ex = axes(n)
    libres = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        if all(abs(math.atan2(math.sin(a - e), math.cos(a - e))) > math.radians(48) for e in ex):
            libres.append(a)
    rnd.shuffle(libres)
    pris = []
    for a in libres:
        if all(abs(math.atan2(math.sin(a - b), math.cos(a - b))) > math.radians(55) for b in pris):
            pris.append(a)
    return [(n[0] + (r - retrait) * math.cos(a), n[1] + (r - retrait) * math.sin(a), n[2], math.degrees(a))
            for a in pris[:combien]]


# gravats et arbres morts en bord de palier, jamais dans les couloirs
for pi, ni in ((1, 3), (1, 6), (1, 8), (4, 1), (4, 3), (6, 1), (7, 2), (7, 4), (7, 6), (8, 1), (8, 3), (8, 7)):
    for k, (x, y, z, a) in enumerate(bords(pi, ni, 2, 110)):
        if k == 0 and node(pi, ni)[1] >= 290:
            nom, h = [('ArbreMortB', 420), ('Souche', 110), ('ArbreMortA', 480)][rnd.randrange(3)]
            prop('Decor/Paliers', nom, x, y, z, h)
        petit('Decor/Paliers', x, y, z, 3, 110, GRAVATS)

# ---- V2 : quelques pieces aux lieux marquants
v2P, v2V = 'Props/SM_Prop_', 'Vegetation/SM_Prop_'


def degage(x, y, z, rayon):
    """le gabarit du heros passe entre la piece et l'axe de tous les chemins qui la touchent."""
    for pa in PATHS:
        for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
            d, zz = seg_dist((x, y), a, b)
            if d < rayon + 110 and abs(zz - z) < 350:
                return False
    return True


def place(nom, x, y, z, h, chemin_mesh, yaw=None):
    """piece avec collision : poussee hors des axes de marche, abandonnee si impossible."""
    bb = unreal.load_asset(V2 + chemin_mesh).get_bounding_box()
    k = h / max(1.0, bb.max.z - bb.min.z)
    rayon = 0.5 * max(bb.max.x - bb.min.x, bb.max.y - bb.min.y) * k
    for pas in (0, 60, 120, 180, 240):
        for i in range(1 if pas == 0 else 8):
            px = x + pas * math.cos(i * math.pi / 4)
            py = y + pas * math.sin(i * math.pi / 4)
            if degage(px, py, z, rayon):
                a = prop('Decor/V2', nom, px, py, z, h, collide=True, yaw=yaw, v2=chemin_mesh)
                if a:
                    return a
    return None


def v2(nom, x, y, z, h, yaw=None, collide=True, sous=v2P):
    if collide:
        return place(nom, x, y, z, h, sous + nom + '_V2', yaw)
    return prop('Decor/V2', nom, x, y, z, h, collide=False, yaw=yaw, v2=sous + nom + '_V2')


# depart : panneau et menhir pres de la fontaine
v2('Panneau', f1[0] + 650, f1[1] - 560, 0, 170, yaw=200)
for x, y, z, a in bords(12, 3, 2, 260):
    v2('Menhir', x, y, z, 420)
# entree de la gorge : arche ruinee a cote du passage, pilier brise en face
for k, (x, y, z, a) in enumerate(bords(1, 0, 2, 200)):
    v2('ArcheRuine' if k == 0 else 'PilierBrise', x, y, z, 520 if k == 0 else 260, yaw=a + 90)
# tete du pont : deux braseros de part et d'autre
for bout, autre in ((PONT[0], PONT[1]), (PONT[1], PONT[0])):
    h_ = math.hypot(autre[0] - bout[0], autre[1] - bout[1])
    ux, uy = (autre[0] - bout[0]) / h_, (autre[1] - bout[1]) / h_
    for s_ in (-1, 1):
        v2('Brasero', bout[0] - ux * 110 - uy * s_ * 290, bout[1] - uy * 110 + ux * s_ * 290, bout[2], 150)
# carriere gnome : chantier abandonne
for (pi, ni), noms in (((8, 2), ('CharretteCassee', 'Tonneau', 'Caisse')), ((8, 4), ('TenteLambeaux', 'CaisseBrisee')),
                       ((8, 6), ('AmasPierres', 'Caisse', 'Tonneau'))):
    pts = bords(pi, ni, 1, 260)
    if not pts:
        continue
    x, y, z, a = pts[0]
    for k, nom in enumerate(noms):
        dx, dy = (0, 0) if k == 0 else (rnd.choice((-1, 1)) * (150 + 40 * k), rnd.choice((-1, 1)) * 130)
        haut = {'CharretteCassee': 190, 'TenteLambeaux': 280, 'AmasPierres': 130}.get(nom, 100)
        if nom == 'CharretteCassee':
            place(nom, x + dx, y + dy, z, haut, v2P + 'CharretteCassee_V3')
        else:
            v2(nom, x + dx, y + dy, z, haut)
# parvis : murs ruines et piliers
for k, (x, y, z, a) in enumerate(bords(8, 8, 4, 220)):
    v2(('MurRuine', 'PilierIntact', 'PilierBrise', 'PilierEnfoui')[k % 4], x, y, z, (300, 480, 280, 220)[k % 4], yaw=a + 90)
# niches a butin
for pi, ni in ((2, 1), (10, 1), (13, 1)):
    for x, y, z, a in bords(pi, ni, 1, 200):
        v2('Fougere', x, y, z, 90, sous=v2V, collide=False)
        v2('Souche', x + 140, y + 90, z, 110, sous=v2V if False else v2P)

# coffres provisoires
for pi, ni in ((13, 1), (2, 1), (10, 1), (4, 3)):
    n = node(pi, ni)[0]
    if pi == 13:
        n = (n[0], n[1] + 600, n[2])   # niche de la prairie : ouverte vers -Y
    v2('Caisse', n[0], n[1] - 300, n[2], 90, yaw=0)

g = node(14, 1)[0]
g = (g[0] + 900, g[1], g[2])       # porte au fond de l'arene
for dy in (-350, 350):
    mesh('Reperes', CUBE, (g[0] + 1000, g[1] + dy, g[2] + 350), (2, 2, 7), material=PIERRE)
mesh('Reperes', CUBE, (g[0] + 1000, g[1], g[2] + 750), (2, 10, 1.5), material=PIERRE)
for dy in (-620, 620):
    v2('StatueUsee', g[0] + 520, g[1] + dy, g[2], 560, yaw=180)
    v2('Brasero', g[0] + 800, g[1] + dy * 0.7, g[2], 160)
lum = spawn(unreal.PointLight, (g[0] + 900, g[1], g[2] + 450))
lum.point_light_component.set_editor_property('intensity', 200000.0)
lum.point_light_component.set_editor_property('attenuation_radius', 4000.0)
lum.point_light_component.set_light_color(unreal.LinearColor(1.0, 0.6, 0.2))
lum.set_folder_path('Reperes')
# lumiere, ciel, navigation
if not MERGE:
    sun = spawn(unreal.DirectionalLight, (0, 0, 8000), rot(-45, 35))
    sun.light_component.set_editor_property('intensity', 2.5)
    for cls in (unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog):
        a = spawn(cls, (0, 0, 2000))
        if cls is unreal.SkyLight:
            a.light_component.set_editor_property('real_time_capture', True)
nav = spawn(unreal.NavMeshBoundsVolume, (5000, 9800, 3000))
nav.set_actor_scale3d(V(160, 140, 40))
nav.set_actor_label('NavBounds_C2b')

if not MERGE:
    les.save_current_level()


# ---------------------------------------------------------------- verification
def floor_z(x, y, z):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, W(x, y, z + 250), W(x, y, z - 400), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else hit.to_tuple()[4].z - OFFSET[2]


TROUS = []
for pa in PATHS:
    w = pa['width']
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        ta, tb = min(ra, d * 0.4), min(rb, d * 0.4)
        for i in range(int(d / 40) + 1):
            s_ = i * 40.0
            z = a[2] + (b[2] - a[2]) * max(0.0, min(1.0, (s_ - ta) / (d - ta - tb)))
            for off in (-(w / 2.0 - 45), -w / 4.0, w / 4.0, w / 2.0 - 45):
                x, y = a[0] + ux * s_ - uy * off, a[1] + uy * s_ + ux * off
                f = floor_z(x, y, z)
                if f is None or f < z - 90:
                    TROUS.append((pa['name'], int(x), int(y), int(z), None if f is None else int(f)))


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
                pts.append(W(a[0] + (b[0] - a[0]) * s / d, a[1] + (b[1] - a[1]) * s / d, a[2] + (b[2] - a[2]) * t + 150))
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
FLOTTANTS = []
for a, g_ in PROPS:
    o, e = a.get_actor_bounds(False)
    if (o.z - e.z) - OFFSET[2] - g_ > 40:
        FLOTTANTS.append(a.get_actor_label())
RESULT = {'trous': len(TROUS), 'trous_ex': TROUS[:12], 'flottants': FLOTTANTS, 'props': len(PROPS), 'acteurs': COUNT, 'pentes_max': SLOPES, 'longueur_m': int(length / 100), 'fontaine': str(fo.get_actor_location()),
          'problemes': PROBLEMS}
