"""MAP-Acte1 -- C4a (canyon) et C4b (desert) "organiques", meme methode que organique_c3.py, dont les fonctions
communes sont relues (contours, barrieres, props, mobs, verification).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal, 'CARTE': 'C4a'})
(Re)cree /Game/Maps/Test/L_<CARTE>_Organique. Coordonnees : x vers l'est, y vers le nord, z, en metres.
"""
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HAB = open(PROJ + 'Outils/habillage_acte1.py', encoding='utf-8').read()
exec(HAB[:HAB.index('# ---------------------------------------------------------------- cartes')])
C3 = open(PROJ + 'Outils/organique_c3.py', encoding='utf-8').read()


def extrait(debut, fin):
    i = C3.index(debut)
    return C3[i:C3.index(fin, i)]


CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder')
SPHERE = unreal.load_asset('/Engine/BasicShapes/Sphere')
CONE = unreal.load_asset('/Engine/BasicShapes/Cone')
CARTE = globals().get('CARTE', 'C4a')
MAP = '/Game/Maps/Test/L_%s_Organique' % CARTE


def G(nom):
    return unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_' + nom)


# ---------------------------------------------------------------- traces
CARTES = {}

CARTES['C4a'] = dict(
    zones={
        '1 Descente': (40, [(170, 10), (205, 6), (228, 30), (214, 55), (226, 72), (196, 84), (168, 68), (178, 44)]),
        '2 Abri (F)': (32, [(150, 100), (188, 94), (220, 104), (232, 132), (206, 146), (212, 162), (176, 168),
                            (146, 150), (138, 122)]),
        '3 Voie haute': (42, [(44, 180), (76, 168), (98, 190), (90, 218), (106, 252), (84, 282), (52, 272), (56, 240),
                              (34, 218)]),
        '4 Gorge': (14, [(268, 172), (296, 164), (312, 196), (300, 224), (318, 254), (296, 290), (270, 280),
                         (276, 246), (256, 222), (272, 200)]),
        '5 Oasis seche': (26, [(148, 282), (180, 266), (206, 278), (236, 270), (250, 304), (228, 320), (234, 344),
                               (196, 354), (178, 338), (150, 342), (134, 314)]),
        '6 Nid': (18, [(312, 326), (340, 316), (362, 338), (354, 368), (326, 374), (304, 354)]),
        '7 Belvedere': (38, [(150, 408), (182, 396), (220, 402), (236, 424), (214, 446), (188, 438), (162, 450),
                             (138, 432)]),
    },
    passages={
        'P12': (14, [(196, 70, 40), (190, 108, 32)]),
        'P23': (10, [(150, 126, 32), (112, 146, 37), (80, 182, 42)]),
        'P24': (12, [(220, 128, 32), (258, 146, 23), (284, 178, 14)]),
        'P35': (10, [(84, 268, 42), (112, 300, 34), (150, 310, 26)]),
        'P45': (11, [(288, 276, 14), (256, 300, 20), (228, 300, 26)]),
        'P56': (9, [(232, 334, 26), (272, 350, 22), (318, 346, 18)]),
        'P57': (14, [(190, 346, 26), (196, 376, 32), (188, 412, 38)]),
        'R1': (9, [(180, 282, 26), (182, 224, 30), (180, 158, 32)]),
        'Sortie': (12, [(188, 430, 38), (188, 486, 38)]),
    },
    piton=(175.0, 222.0, 78.0, 95.0), mer=None, bords=(-90, 470, -60, 520),
    paroi=(9.0, 16.0), plateau=(52.0, 16.0),
    sol=('TerreOcre', 'RocheOcre', (0.72, 0.8, 0.88)), peau=(('RocheOcre', (0.9, 0.8, 0.75)), ('RocheOcre', (0.5, 0.4, 0.35))),
    porte=('C4a_R1', 181.0, 250.0, 0.0, 6.0), fontaine=(168, 130), depart=(196, 24, 90),
    mobs=[(68, 228, ['Loup', 'Loup', 'Loup'], 18, 'loups maigres'),
          (286, 232, ['Taupe', 'Taupe', 'Blob'], 18, 'scorpions'),
          (190, 312, ['Loup', 'Taupe', 'Blob'], 19, ''),
          (334, 348, ['Taupe', 'Taupe', 'Taupe'], 19, 'nid, facultatif')],
    garde=[(196, 24), (168, 130), (68, 228), (286, 232), (190, 312), (334, 348), (188, 424)],
    soleil=(-52, 25, 5.0, 3.0), brume=(0.014, (0.55, 0.3, 0.15), 0.85),
    vue=((190, -110, 330), (-46, 0)), vue_sol=((188, 410), 90),
)

# C4a reduit (27/12/2026) : une halte avec la fontaine, puis le belvedere (arene du Fauve)
CARTES['C4aB'] = dict(
    CARTES['C4a'],
    zones={'6 Halte': (38, [(170, 350), (208, 346), (218, 370), (200, 388), (172, 380), (164, 364)]),
           '7 Belvedere': CARTES['C4a']['zones']['7 Belvedere']},
    passages={'Entree': (16, [(188, 326, 40), (190, 362, 38)]),
              'P67': (14, [(190, 374, 38), (188, 412, 38)]),
              'Sortie': (12, [(188, 430, 38), (188, 486, 38)])},
    piton=None, porte=None, mobs=[], fontaine=(184, 366), depart=(188, 334, 90),
    garde=[(188, 334), (184, 366), (188, 424)], vue=((190, 250, 200), (-35, 0)), vue_sol=((188, 370), 90),
)

CARTES['C4b'] = dict(
    zones={
        '1 Dunes': (10, [(190, 8), (230, 4), (262, 24), (250, 52), (268, 74), (232, 90), (196, 78), (170, 50),
                         (182, 30)]),
        '2 Caravane (F)': (6, [(150, 104), (196, 98), (236, 108), (250, 136), (224, 164), (178, 170), (140, 152),
                               (132, 126)]),
        '3 Oasis': (3, [(96, 190), (140, 178), (176, 190), (182, 220), (160, 248), (118, 252), (84, 230), (80, 206)]),
        '4 Puits': (9, [(30, 108), (66, 96), (90, 118), (78, 142), (44, 146), (24, 128)]),
        '5 Ruines': (12, [(300, 150), (342, 132), (376, 150), (388, 186), (362, 212), (318, 204), (292, 180)]),
        '6 Poste': (8, [(216, 218), (262, 208), (300, 224), (308, 262), (280, 284), (232, 280), (206, 250)]),
        '7 Capitaine': (8, [(170, 292), (204, 282), (232, 300), (236, 334), (208, 352), (172, 344), (156, 316)]),
    },
    passages={
        'P12': (18, [(222, 72, 10), (196, 118, 6)]),
        'P23': (18, [(160, 150, 6), (140, 196, 3)]),
        'P24': (10, [(144, 132, 6), (72, 124, 9)]),
        'P25': (12, [(236, 130, 6), (272, 140, 9), (312, 166, 12)]),
        'Breche': (12, [(232, 150, 6), (270, 188, 7), (260, 228, 8)]),
        'R1': (6, [(226, 248, 8), (196, 236, 5), (164, 226, 3)]),
        'P67': (14, [(230, 272, 8), (205, 300, 8)]),
        'Sortie': (12, [(176, 330, 8), (130, 350, 5), (70, 362, 2), (30, 388, 2)]),
    },
    piton=None, mer=(-20.0, 92.0), bords=(-110, 480, -60, 440),
    paroi=(2.5, 4.0), plateau=(9.0, 9.0),
    sol=('Sable', 'RocheOcre', (1, 1, 1)), peau=(('RocheOcre', (1.1, 1.0, 0.9)), ('Adobe', (0.6, 0.45, 0.35))),
    porte=('C4b_R1', 196.0, 236.0, -75.0, 6.0), fontaine=(160, 128), depart=(214, 22, 90),
    mobs=[(214, 142, ['Knight', 'Knight'], 20, 'soldats'),
          (126, 218, ['Loup', 'Loup', 'Taupe'], 20, ''),
          (342, 176, ['Blob', 'Taupe', 'Taupe'], 21, 'ruines, facultatif'),
          (56, 122, ['Taupe', 'Blob'], 21, 'puits, facultatif'),
          (260, 252, ['Knight', 'Knight', 'Knight'], 22, 'poste imperial'),
          (196, 318, ['Knight'], 23, 'capitaine (boss 4)')],
    garde=[(214, 22), (160, 128), (126, 218), (342, 176), (56, 122), (260, 252), (196, 318)],
    soleil=(-55, -20, 7.0, 2.2), brume=(0.006, (0.6, 0.45, 0.3), 0.8),
    vue=((200, -100, 290), (-46, 0)), vue_sol=((214, 66), 92),
)



def reduire(src, k):
    pt = lambda p: (p[0] * k, p[1] * k)
    d = dict(src)
    d['zones'] = {n: (z, [pt(q) for q in c]) for n, (z, c) in src['zones'].items()}
    d['passages'] = {n: (w * 0.85, [(q[0] * k, q[1] * k, q[2]) for q in c]) for n, (w, c) in src['passages'].items()}
    d['bords'] = tuple(v * k for v in src['bords'])
    d['mobs'] = [(x * k, y * k) + tuple(r) for x, y, *r in src['mobs']]
    d['garde'] = [pt(q) for q in src['garde']]
    d['porte'] = (src['porte'][0], src['porte'][1] * k, src['porte'][2] * k) + src['porte'][3:]
    d['fontaine'] = pt(src['fontaine'])
    d['depart'] = pt(src['depart'][:2]) + src['depart'][2:]
    d['mer'] = tuple(v * k for v in src['mer'])
    d['vue'] = ((src['vue'][0][0] * k, src['vue'][0][1] * k, src['vue'][0][2] * k), src['vue'][1])
    d['vue_sol'] = (pt(src['vue_sol'][0]), src['vue_sol'][1])
    d['ech'] = k
    return d


CARTES['C4bR'] = reduire(CARTES['C4b'], 0.72)
CARTES['C5'] = dict(
    zones={
        '1 Arrivee': (1, [(150, 2), (178, 0), (188, 24), (170, 42), (146, 34)]),
        '2 Porte': (1, [(118, 40), (150, 36), (158, 62), (136, 76), (112, 66)]),
        '3 Place (F)': (2, [(64, 62), (100, 56), (132, 74), (136, 108), (112, 130), (76, 128), (56, 100)]),
        '4 Marche': (2, [(96, 122), (128, 116), (146, 138), (132, 162), (102, 156)]),
        '5 Maison': (3, [(46, 128), (80, 126), (90, 152), (70, 170), (42, 160)]),
        '6 Entrepot': (2, [(120, 46), (90, 30), (62, 34), (58, 58), (88, 66)]),
        '7 Quais': (1, [(12, 70), (56, 66), (66, 98), (52, 124), (14, 120)]),
    },
    passages={
        'P12': (10, [(162, 30, 1), (138, 56, 1)]),
        'P23': (9, [(128, 66, 1), (112, 86, 2)]),
        'P34': (10, [(108, 114, 2), (116, 134, 2)]),
        'P35': (10, [(80, 116, 2), (68, 142, 3)]),
        'P36': (8, [(84, 76, 2), (78, 50, 2)]),
        'P37': (12, [(72, 96, 2), (44, 94, 1)]),
    },
    piton=None, mer=(8.0, 8.0), bords=(-60, 240, -60, 230), paroi=(2.0, 3.5), plateau=(6.0, 5.0),
    sol=('Sable', 'Adobe', (1, 1, 1)), peau=(('Adobe', (1.0, 0.95, 0.85)), ('Adobe', (0.6, 0.45, 0.35))),
    porte=None, fontaine=(96, 92), depart=(166, 16, 135), mobs=[], garde=[(166, 16), (96, 92)],
    soleil=(-20, -75, 5.0, 4.0), brume=(0.004, (0.7, 0.4, 0.25), 0.7),
    vue=((100, -70, 130), (-40, 0)), vue_sol=((140, 58), 135),
)

P = CARTES[CARTE]
ZONES, PASSAGES, GARDE = P['zones'], P['passages'], P['garde']


# ---------------------------------------------------------------- hauteurs
exec(extrait('def seg(', 'def lave('))
BOITES = {k: bords_poly(v[1]) for k, v in ZONES.items()}


def lave(px, py):
    return 1e9, 0.0


def cote(y):
    if not P['mer']:
        return -1e9
    a, b = P['mer']
    return a + (b - a) * doux((y - 280) / 90.0) + (bruit(y / 45.0, 3.0) - 0.5) * 34 + (bruit(y / 13.0, 9.0) - 0.5) * 10


def champ(x, y):
    """(hauteur du terrain, distance signee jouable)."""
    d, z = jouable(x, y)
    sol = z + (bruit(x / 9.0, y / 9.0) - 0.5) * 0.6
    if d > 0:
        p0, p1 = P['paroi']
        h = sol + (p0 + (p1 - p0) * bruit(x / 37.0, y / 37.0)) * doux((d - 0.5) / 8.0)
        h += (bruit(x / 6.0, y / 6.0) - 0.5) * 3.0 * doux((d - 2) / 8.0)
        base, var = P['plateau']
        pays = base + (bruit(x / 70.0, y / 70.0) - 0.5) * var
        if CARTE in ('C4a', 'C4aB'):
            pays += (6.0 - pays) * doux((y - 448) / 30.0)          # le plateau s'ouvre au nord du belvedere
        else:
            pays += abs(bruit(x / 34.0, y / 19.0) - 0.5) * 13.0      # dunes
        h += (pays - h) * doux((d - 12) / 45.0)
        if P['piton']:
            px, py, r, haut = P['piton']
            k = max(0.0, 1.0 - math.hypot(x - px, y - py) / r)
            v = haut * k ** 0.8 * (0.8 + 0.4 * bruit(x / 11.0, y / 11.0))
            h += max(0.0, v - h) * doux((d - 1) / 10.0)
    else:
        h = sol
    ouest = cote(y) - x
    if ouest > -6 and d > 0.5:
        h += (-7.0 - h) * doux((ouest + 6) / 10.0) * doux((d - 0.5) / 3.0)
    return h, d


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

s_, r_, t_ = P['sol']
sol_mat = terrain_mi('Terrain_%s_Org' % CARTE, s_, r_, t_)
MEL.set_material_instance_scalar_parameter_value(sol_mat, 'TileSol', 1150.0)
EAL.save_loaded_asset(sol_mat)
(pr, tr), (pb, tb) = P['peau']
peaux(terrain_mi('Peau_%s_Roche' % CARTE, pr, pr, tr), terrain_mi('Peau_%s_Bois' % CARTE, pb, pb, tb))

X0, X1, Y0, Y1 = P['bords']
XS = [X0 + 2.0 * i for i in range(int((X1 - X0) / 2) + 1)]
YS = [Y0 + 2.0 * i for i in range(int((Y1 - Y0) / 2) + 1)]
# couronne grossiere autour, pour l'horizon
XS = [X0 - 16.0 * i for i in range(14, 0, -1)] + XS + [XS[-1] + 16.0 * i for i in range(1, 15)]
YS = [Y0 - 16.0 * i for i in range(8, 0, -1)] + YS + [YS[-1] + 16.0 * i for i in range(1, 21)]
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
        tris.append(unreal.IntVector(a, b, c))
        tris.append(unreal.IntVector(b, d, c))
sm = fabrique('SM_%s_Organique' % CARTE, verts, tris, cols, sol_mat)
body = sm.get_editor_property('body_setup')
body.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
EAL.save_loaded_asset(sm)
t = poser(sm, 0, 0, 0, dossier='Terrain')
tc = t.static_mesh_component
tc.set_collision_profile_name('BlockAll')
tc.set_editor_property('can_ever_affect_navigation', True)

exec(extrait('def U(x, y, z):', '# barrieres invisibles'))
exec(extrait('# barrieres invisibles', '# mer, coulee de lave'))
exec(extrait('def obstacle(', '# ---------------------------------------------------------------- gameplay'
             ).split('# obstacles dans les zones')[0])
GARDE = P['garde']                                   # le bloc relu ci-dessus redefinit celui de C3
if P['mer']:
    bloc(-300, 200, -2.0, 700, 900, 1.0, G('Mer'), dossier='Mer')

# porte de raccourci
if P['porte']:
    nom, x, y, yaw, larg = P['porte']
    a = eas.spawn_actor_from_class(EAL.load_blueprint_class('/Game/Systems/World/BP_Shortcut_Door'),
                                   V(*U(x, y, jouable(x, y)[1] - 0.4)), rot(0, yaw))
    a.set_actor_label(nom)
    a.set_folder_path('Gameplay')
    for k, v in (('ShortcutID', 'Shortcut_%s_Org' % nom), ('bOpenFromFront', True), ('OpenedHeight', 480.0),
                 ('bKeepCollisionWhenOpen', False), ('OpenDuration', 3.0), ('ActionText', unreal.Text('Ouvrir'))):
        a.set_editor_property(k, v)
    for k, v in (('relative_scale3d', V(0.4, larg + 2.0, 4.5)), ('relative_location', V(0, 0, 225))):
        a.get_editor_property('DoorMesh').set_editor_property(k, v)

# ---------------------------------------------------------------- decor propre a la carte
bois = G('Bois')


def anneau_zone(zone, rayons, haut, seed):
    """rochers au pied des parois d'une zone."""
    disperse(['RocheGrosse', 'RocheMoyenne'], rayons, -40, -5, haut[0], haut[1], False, seed, zone, 0.45)
    disperse(['AmasPierres'], 6, -40, -2, 0.5, 1.2, False, seed + 50, zone)


ECH = P.get('ech', 1.0)
if CARTE in ('C4a', 'C4aB'):
    for k, zone in enumerate(ZONES):
        if zone != '1 Descente':
            anneau_zone(zone, 4, (1.5, 3.5), 20 + k)
    # arches de la voie haute
    mi = terrain_mi('Peau_C4a_Arche', 'RocheOcre', 'RocheOcre', (0.85, 0.7, 0.65))
    for ax_, ay_, yaw_ in ((74, 196, 20.0), (78, 250, -25.0)) if CARTE == 'C4a' else ():
        z_ = jouable(ax_, ay_)[1]
        ux, uy = math.cos(math.radians(yaw_)), math.sin(math.radians(yaw_))
        for s in (-1, 1):
            bloc(ax_ + ux * 9 * s, ay_ - uy * 9 * s, z_ + 5, 3.5, 3.5, 11, mi, yaw=yaw_, collide=True)
        bloc(ax_, ay_, z_ + 11.5, 22, 3.0, 2.5, mi, yaw=yaw_)
    if '5 Oasis seche' in ZONES:
        disperse(['ArbreMortA', 'ArbreMortB'], 12, -40, -3, 3, 5, True, 3, '5 Oasis seche', 0.07)
    disperse(['RocheGrosse'], 420, 0.8, 8, 2.5, 8, False, 5, boite=(0, 400, 0, 480))
    disperse(['RocheMoyenne', 'AmasPierres'], 320, 0.3, 4, 0.8, 2.2, False, 6, boite=(0, 400, 0, 480))
    disperse(['RocheGrosse'], 90, 14, 70, 5, 14, False, 8, boite=(-60, 440, -40, 500))
    # Arbre Mana, tres loin au nord
    for m_, dx, z_, sx, sz, pitch_, mat_ in (
            (CYL, 0, 190, 90, 380, 0, 'ManaTronc'), (CYL, -60, 410, 34, 190, 38, 'ManaTronc'),
            (CYL, 65, 430, 30, 200, -42, 'ManaTronc'), (CYL, 5, 470, 22, 190, 8, 'ManaTronc'),
            (SPHERE, -130, 480, 130, 80, 0, 'ManaFeuilles'), (SPHERE, 140, 510, 100, 65, 0, 'ManaFeuilles'),
            (SPHERE, 20, 575, 80, 55, 0, 'ManaFeuilles')):
        o = poser(m_, *U(190 + dx, 2700, z_), (sx, sx, sz), 0, G(mat_), 'Horizon', 0.0, False)
        o.set_actor_rotation(unreal.Rotator(roll=pitch_, pitch=0, yaw=0), False)
elif CARTE == 'C5':
    adobe = terrain_mi('Peau_C5_Mur', 'Adobe', 'Adobe', (0.95, 0.85, 0.7))
    toit = terrain_mi('Peau_C5_Toit', 'Adobe', 'Adobe', (0.6, 0.35, 0.25))

    def maison(x, y, lx, ly, h, yaw=0.0):
        z_ = jouable(x, y)[1]
        bloc(x, y, z_ + h / 2, lx, ly, h, adobe, yaw=yaw, collide=True)
        bloc(x, y, z_ + h + 0.4, lx + 1.0, ly + 1.0, 0.8, toit, yaw=yaw)
        bloc(x + lx / 2 + 0.1, y, z_ + 1.2, 0.3, 1.6, 2.4, bois, yaw=yaw)

    for x, y, lx, ly, h, yaw in ((60, 76, 7, 8, 4.5, 10), (128, 96, 8, 7, 5, -15), (90, 140, 7, 9, 4, 30),
                                 (52, 152, 10, 8, 6, 0), (136, 150, 6, 7, 4, 20), (116, 40, 7, 6, 4, -30),
                                 (70, 44, 12, 9, 6.5, 5), (148, 70, 6, 6, 4, 0), (108, 62, 5, 6, 3.5, 40)):
        maison(x, y, lx, ly, h, yaw)
    for y in (48, 64):                                       # porte tenue par l'Empire
        bloc(133 - (y - 48) * 0.9, y - 6, jouable(130, 56)[1] + 3.5, 2.5, 2.5, 7, G('Imperial'), collide=True)
    for x, y in ((104, 140), (114, 150), (124, 136)):        # etals
        z_ = jouable(x, y)[1]
        bloc(x, y, z_ + 0.5, 3.0, 1.4, 1.0, bois, collide=True)
        bloc(x, y, z_ + 2.6, 3.8, 2.6, 0.15, G('Imperial' if x == 114 else 'Adobe'))
        for dx in (-1.7, 1.7):
            bloc(x + dx, y, z_ + 1.3, 0.2, 0.2, 2.6, bois)
    for y in (80, 108):                                      # pontons et bateau
        bloc(-6, y, 0.7, 40, 5, 0.6, bois, collide=True)
        for x in (-22, -10, 2):
            bloc(x, y - 2.3, -0.5, 0.6, 0.6, 3.0, bois)
    bloc(-22, 94, 0.3, 14, 8, 3.0, bois, yaw=4)
    bloc(-22, 94, 7, 0.6, 0.6, 12, bois)
    bloc(-21, 94, 9, 0.2, 7, 6, adobe)
    for x, y in ((56, 92), (108, 92), (90, 62), (90, 122)):
        z_ = jouable(x, y)[1]
        prop('TorchePied', *U(x, y, z_), 220)
    for x, y in ((24, 74), (30, 116), (40, 100), (66, 58), (70, 54), (100, 44)):
        z_ = jouable(x, y)[1]
        prop(random.choice(['Caisse', 'Tonneau']), *U(x, y, z_), 110)
        obstacle(x, y, 0.6, 2.0)
    random.seed(12)
    n = 0
    while n < 34:
        x, y = random.uniform(10, 200), random.uniform(0, 190)
        h_, d_ = champ(x, y)
        if not 0.5 < d_ < 14 or h_ < 0.5:
            continue
        palmier(*U(x, y, h_), random.uniform(650, 1000))
        n += 1
    disperse(['RocheMoyenne', 'AmasPierres'], 90, 0.5, 10, 0.6, 2.0, False, 6, boite=(0, 200, -20, 200))
else:
    for k, zone in enumerate(('2 Caravane (F)', '4 Puits', '5 Ruines')):
        anneau_zone(zone, 3, (1.0, 2.5), 20 + k)
    # oasis : eau et palmiers
    poser(CYL, *U(122 * ECH, 214 * ECH, jouable(122 * ECH, 214 * ECH)[1] - 0.3), (22 * ECH, 22 * ECH, 0.8), 0, G('Mer'), 'Decor')
    obstacle(122 * ECH, 214 * ECH, 10.0 * ECH, 2.0)
    random.seed(4)
    n = 0
    while n < 30:
        x, y = random.uniform(70 * ECH, 195 * ECH), random.uniform(170 * ECH, 262 * ECH)
        h, d = champ(x, y)
        if d > 5 or math.hypot(x - 122 * ECH, y - 214 * ECH) < 13 * ECH or not libre(x, y, 10):
            continue
        palmier(*U(x, y, h), random.uniform(600, 950))
        if d < 0:
            obstacle(x, y, 0.5)
        n += 1
    # caravane : chariots renverses
    for x, y, yaw_ in ((148, 140, 25.0), (204, 110, -40.0), (232, 116, 70.0)):
        x, y = x * ECH, y * ECH
        z_ = jouable(x, y)[1]
        bloc(x, y, z_ + 1.1, 5, 2.4, 2.2, bois, yaw=yaw_, collide=True)
        bloc(x + 3.5, y + 1.5, z_ + 0.5, 1.4, 1.4, 1.0, bois, yaw=yaw_ + 30, collide=True)
    # ruines : colonnes brisees
    random.seed(9)
    mi = terrain_mi('Peau_C4b_Ruine', 'Adobe', 'Adobe', (0.9, 0.85, 0.75))
    for x, y in ((310, 162), (322, 192), (352, 154), (370, 180), (348, 200), (318, 146), (338, 168)):
        x, y = x * ECH, y * ECH
        haut = random.uniform(1.5, 8.0)
        o = poser(CYL, *U(x, y, jouable(x, y)[1] + haut / 2 - 0.2), (2.2, 2.2, haut), 0, mi, 'Decor')
        o.static_mesh_component.set_collision_profile_name('BlockAll')
    # poste imperial : palissade sur le contour, ouverte aux passages ; tentes
    pts = ZONES['6 Poste'][1]
    fer = G('Imperial')
    for a_, b_ in zip(pts, pts[1:] + pts[:1]):
        lg = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        for i in range(int(lg / 1.6) + 1):
            k = i / (int(lg / 1.6) + 1)
            x, y = a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k
            if any(seg(x, y, p, q)[0] < w / 2 + 1 for w, pp in PASSAGES.values() for p, q in zip(pp, pp[1:])):
                continue
            bloc(x, y, jouable(x, y)[1] + 2.2, 0.8, 0.8, 4.8, bois, collide=True)
    for x, y in ((236, 228), (290, 240), (262, 272)):
        x, y = x * ECH, y * ECH
        z_ = jouable(x, y)[1]
        bloc(x, y, z_ + 1.2, 6, 5, 2.4, fer, collide=True)
        poser(CONE, *U(x, y, z_ + 3.6), (7.5, 8.5, 2.6), 0, fer, 'Decor')
    # mats pour s'orienter
    for x, y in ((206, 92), (158, 178), (250, 186), (276, 292)):
        x, y = x * ECH, y * ECH
        z_ = champ(x, y)[0]
        bloc(x, y, z_ + 8, 0.4, 0.4, 16, bois)
        bloc(x + 1.6, y, z_ + 14.5, 3.0, 0.15, 2.0, fer)
    disperse(['RocheMoyenne', 'AmasPierres'], 170, 0.5, 8, 0.6, 2.0, False, 6, boite=(0, 300, -15, 300))
    disperse(['RocheGrosse'], 110, 2, 45, 2, 6, False, 5, boite=(0, 310, -20, 300))
    disperse(['ArbreMortA', 'ArbreMortB'], 30, 1, 25, 2.5, 5, True, 7, boite=(0, 300, -15, 300))

# aucun prop dans le passage d'un raccourci ou d'un couloir etroit
for a in list(eas.get_all_level_actors()):
    if str(a.get_folder_path()) != 'Habillage/Props':
        continue
    o, e = a.get_actor_bounds(False)
    x, y, r = o.y / 100.0, o.x / 100.0, max(e.x, e.y) / 100.0
    if any(seg(x, y, p, q)[0] < r + 1.0 for w, pp in PASSAGES.values() if w <= 8 for p, q in zip(pp, pp[1:])):
        eas.destroy_actor(a)

# ---------------------------------------------------------------- gameplay
exec(extrait('def mobs(', 'mobs(318,'))        # la fonction seule, pas les mobs de C3
for m_ in P['mobs']:
    mobs(*m_)

fx, fy = P['fontaine']
f = eas.spawn_actor_from_class(EAL.load_blueprint_class('/Game/Systems/Save/BP_Fountain_Actor'),
                               V(*U(fx, fy, sol_z(fx, fy))), rot())
f.set_actor_label('F_' + CARTE)
f.set_folder_path('Gameplay')
for c in f.get_components_by_class(unreal.ActorComponent):
    if 'FountainComponent' in c.get_class().get_name():
        c.set_editor_property('FountainID', 'Fountain_%s_Organique' % CARTE)

x, y, yaw = P['depart']
ps = eas.spawn_actor_from_class(unreal.PlayerStart, V(*U(x, y, sol_z(x, y) + 1.2)), rot(0, yaw - 90))
ps.set_folder_path('Gameplay')
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, V(*U(200, 220, 25)), rot())
nav.set_actor_scale3d(V(260, 230, 40))
nav.set_folder_path('Nav')

pitch_, yaw_, i_sun, i_sky = P['soleil']
sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 9000), rot(pitch_, yaw_))
sun.light_component.set_intensity(i_sun)
sl = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 9000), rot())
sl.light_component.set_editor_property('real_time_capture', True)
sl.light_component.set_intensity(i_sky)
atm = eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0), rot())
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0), rot())
c = fog.component
dens, teinte, opac = P['brume']
for k, v in (('fog_density', dens), ('fog_height_falloff', 0.02), ('fog_max_opacity', opac),
             ('start_distance', 3000.0), ('fog_inscattering_luminance', unreal.LinearColor(*teinte, 1))):
    c.set_editor_property(k, v)
for a in (sun, sl, atm, fog):
    a.set_folder_path('Ciel')
les.save_current_level()

# ---------------------------------------------------------------- verification et apercus
exec(extrait('# ---------------------------------------------------------------- verification', '# apercus'))
S = 'C:/Users/nmarc/AppData/Local/Temp/claude/s/573518678698/scratchpad'
rt = unreal.RenderingLibrary.create_render_target2d(world, 900, 700, unreal.TextureRenderTargetFormat.RTF_RGBA8)
(vx, vy, vz), (vp, _) = P['vue']
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, V(*U(vx, vy, vz)), rot(vp, 0))
c = cap.capture_component2d
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 70)
fl = unreal.EngineShowFlagsSetting()
fl.set_editor_property('show_flag_name', 'Fog')
fl.set_editor_property('enabled', False)
c.set_editor_property('show_flag_settings', [fl])
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, '%s_haut.png' % CARTE)
c.set_editor_property('show_flag_settings', [])
(sx_, sy_), syaw = P['vue_sol']
cap.set_actor_location_and_rotation(V(*U(sx_, sy_, sol_z(sx_, sy_) + 4)), rot(1, syaw - 90), False, False)
c.capture_scene()
unreal.RenderingLibrary.export_render_target(world, rt, S, '%s_sol.png' % CARTE)
eas.destroy_actor(cap)
RESULT = {'carte': CARTE, 'barrieres': NB_BAR, 'sommets': nx * ny, 'nb_trous': len(TROUS), 'trous': TROUS[:8],
          'bloque': BLOQUE, 'pentes_max': PENTES}
