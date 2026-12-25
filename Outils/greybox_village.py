"""MAP-VillageGnome -- greybox DANS la montagne, derriere l'arene du Gardien (Boss2) : tunnel, village
troglodyte, Mines, ascenseur, salle du Jewel, sortie ouest (scellee tant que le Jewel vit).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal, 'MODE': 'test'})
MODE 'test'   : (re)cree /Game/Maps/Test/L_C2c_Greybox, seule.
MODE 'region' : ajoute la meme chose a /Game/Maps/L_C2_Region SANS relancer fusion_c2.py (retouches gardees) :
                seuls les dossiers Village / Mines sont recrees, l'arene est ouverte et la montagne regeneree.
Coordonnees = monde de L_C2_Region (cm).
"""
import math
import random
import unreal

MODE = globals().get('MODE', 'test')
TEST_MAP = '/Game/Maps/Test/L_C2c_Greybox'
REGION = '/Game/Maps/L_C2_Region'
OUTILS = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Outils/'
C2B = open(OUTILS + 'greybox_c2b.py', encoding='utf-8').read()
BARRE = '# ---------------------------------------------------------------- '


def bloc(src, debut, fin):
    """extrait d'un autre script, entre deux reperes (reutilise ses fonctions sans le relancer)."""
    i = src.index(debut) if debut else 0
    return src[i:src.index(fin, i)]


# outils de greybox_c2b.py : W, spawn, rot, mat, mesh, text, trimmed, seg_dist, blocked, wall, bp, shortcut, lift
exec(bloc(C2B, None, BARRE + 'trace des chemins'))
exec(bloc(C2B, BARRE + 'outils de geometrie', BARRE + 'raccourcis (definis'))
exec(bloc(C2B, 'def bp(', 'def ramp('))
exec(bloc(C2B, 'def lift(', "lift('R2"))

ARENE = (50200.0, 15160.0, 6600.0)
HAUT = 600.0
assert not les.is_in_play_in_editor()


def chemin(name, width, pts):
    """pts : (x, y, z, rayon du palier ou None)."""
    return {'name': name, 'width': width, 'nodes': [((x, y, z), r or width / 2.0) for x, y, z, r in pts]}


# ---------------------------------------------------------------- trace
E = (65000, 14000, 7000)          # entree des Mines, bord est du village
# trois etages sous le village : A (-12 m), B (-24 m), C (-36 m), salle du Jewel (-58 m)
A0, A1, A2 = (69000, 14000, 5800), (70000, 17500, 5800), (74500, 18500, 5800)
B1, B2, B3 = (78500, 16500, 4600), (76000, 13500, 4600), (73500, 13000, 4600)
C1, C2, C3 = (77000, 9500, 3400), (73000, 9000, 3400), (69500, 10500, 3400)
# grand monte-charge : du fond (C) a la salle d'entree des Mines (avec la descente et la porte)
M_X, M_Y = 69000.0, 12900.0
M_BAS = (69000, 12200, 3400)
# ascenseur du boss
BAS2, HAUT2, JEWEL = (70500, 12000, 3400), (71900, 12000, 1200), (74500, 12000, 1200)
PUITS2 = (71200.0, 12000.0)
H_VILLAGE, H_JEWEL = 2800.0, 1400.0
V_C, V_R = (61000.0, 14000.0), 4000.0

FERMES = [
    chemin('Tunnel', 500, [(51800, 15160, 6600, 250), (54500, 15160, 6600, 400), (56500, 14000, 7000, 400),
                           (57300, 14000, 7000, 300)]),
    chemin('Mine_Descente', 500, [E + (300,), A0 + (900,)]),
    chemin('Mine_A', 550, [A0 + (900,), A1 + (900,), A2 + (600,)]),
    chemin('Mine_A_B', 500, [A2 + (600,), B1 + (800,)]),
    chemin('Mine_B', 550, [B1 + (800,), B2 + (900,), B3 + (600,)]),
    chemin('Mine_Porte', 450, [B3 + (600,), A0 + (900,)]),
    chemin('Mine_B_C', 500, [B3 + (600,), C1 + (700,)]),
    chemin('Mine_C', 550, [C1 + (700,), C2 + (900,), C3 + (800,)]),
    chemin('Mine_Station', 500, [C3 + (800,), M_BAS + (500,)]),
    chemin('Mine_Boss', 500, [C3 + (800,), BAS2 + (500,)]),
    chemin('Jewel_Salle', 600, [HAUT2 + (500,), JEWEL + (1800,)]),
    chemin('Sortie_Ouest', 500, [(61000, 10300, 7000, 300), (61000, 8200, 7000, 500)]),
]
VILLAGE = chemin('Village', 600, [(57300, 14000, 7000, 300), (61000, 14000, 7000, 4000), E + (300,)])
PATHS = [VILLAGE] + FERMES

MONTE = ((M_X, M_Y, 3400.0), (M_X, M_Y, 5800.0))
NACELLE = ((0.0, 0.0, -9e5), (1.0, 0.0, -9e5))
HOLES = [((M_X, M_Y + 210, 5800.0), 0.0, 1.0, 240), ((M_X, M_Y - 210, 3400.0), 0.0, 1.0, 200),
         ((PUITS2[0] - 210, PUITS2[1], 3400.0), 1.0, 0.0, 200), ((PUITS2[0] + 210, PUITS2[1], 1200.0), 1.0, 0.0, 200)]

# ---------------------------------------------------------------- carte
if MODE == 'test':
    if not les.new_level(TEST_MAP):
        les.load_level(TEST_MAP)
        for a in list(eas.get_all_level_actors()):
            if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
                eas.destroy_actor(a)
else:
    les.load_level(REGION)
    for a in list(eas.get_all_level_actors()):
        if str(a.get_folder_path()).split('/')[0] in ('Village', 'Mines'):
            eas.destroy_actor(a)
world = ues.get_editor_world()
if MODE == 'test':
    world.get_world_settings().set_editor_property(
        'default_game_mode', EAL.load_blueprint_class('/Game/Core/BP_SoM_GameMode'))

_mesh = mesh
ZONE = ['Village']


def mesh(folder, m, loc, scale, r=None, material=None, hidden=False, collide=True):
    """range tout sous Village/ ou Mines/ (relance = suppression de ces deux dossiers)."""
    return _mesh(ZONE[0] + '/' + folder.split('/')[-1], m, loc, scale, r, material, hidden, collide)


def range_(a, sous):
    a.set_folder_path(ZONE[0] + '/' + sous)
    return a


def lumiere(x, y, z, force=30000.0, portee=2200.0):
    li = spawn(unreal.PointLight, (x, y, z))
    c = li.point_light_component
    c.set_editor_property('intensity', force)
    c.set_editor_property('attenuation_radius', portee)
    c.set_light_color(unreal.LinearColor(1.0, 0.6, 0.25))
    range_(li, 'Lumieres')


def sol(pa):
    for n, r in pa['nodes']:
        mesh(pa['name'], CYL, (n[0], n[1], n[2] - 50), (r / 50, r / 50, 1.0), material=PIERRE)
    for (a, b, ux, uy), seg in zip(trimmed(pa), zip(pa['nodes'], pa['nodes'][1:])):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        pitch = math.atan2(b[2] - a[2], h)
        ln = math.hypot(h, b[2] - a[2]) + 40
        yaw = math.degrees(math.atan2(uy, ux))
        c = ((a[0] + b[0]) / 2 + ux * math.sin(pitch) * 50, (a[1] + b[1]) / 2 + uy * math.sin(pitch) * 50,
             (a[2] + b[2]) / 2 - math.cos(pitch) * 50 - 1)
        mesh(pa['name'], CUBE, c, (ln / 100, pa['width'] / 100, 1.0), rot(math.degrees(pitch), yaw), PIERRE)
        for (n, r), e in zip(seg, (a, b)):
            d = math.hypot(e[0] - n[0], e[1] - n[1])
            if d > 5:
                mesh(pa['name'], CUBE, ((n[0] + e[0]) / 2, (n[1] + e[1]) / 2, n[2] - 51.5),
                     ((d + 30) / 100, pa['width'] / 100, 1.0), rot(0, yaw), PIERRE)


def mur_plein(a, b, haut=HAUT, linteau=False):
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
        bas = -80.0
        if blocked(p):
            if not linteau:
                continue
            bas = HAUT                      # grande salle : mur au-dessus du passage
        mesh('Parois', CUBE, (p[0], p[1], p[2] + (bas + haut) / 2), (ln / 100, 0.6, (haut - bas) / 100),
             rot(pitch, yaw), PIERRE)


def au_village(x, y, z):
    return math.hypot(x - V_C[0], y - V_C[1]) < V_R and abs(z - 7000) < 100


def salle(n, r, haut):
    """caverne ronde : parois hautes, voute."""
    for a, b in anneau(n, r, 140 if r < 2000 else 160):
        mur_plein(a, b, haut, linteau=True)
    mesh('Plafonds', CYL, (n[0], n[1], n[2] + haut + 50), ((r + 100) / 50, (r + 100) / 50, 1.0), material=PIERRE)


def anneau(n, r, pas):
    k = max(10, int(2 * math.pi * r / pas))
    pts = [(n[0] + (r + 30) * math.cos(2 * math.pi * i / k), n[1] + (r + 30) * math.sin(2 * math.pi * i / k), n[2])
           for i in range(k + 1)]
    return list(zip(pts, pts[1:]))


def ferme(pa):
    """galerie : sol, parois, plafond, lumieres. Rien au-dessus du sol a l'interieur du village."""
    sol(pa)
    w = pa['width']
    for n, r in pa['nodes']:
        if (pa['name'] == 'Tunnel' and n[0] < 52000) or au_village(*n) or (n[0], n[1]) == (JEWEL[0], JEWEL[1]):
            continue
        # pas de debord de plafond au-dessus d'un puits d'ascenseur
        marge = 0 if (n[0], n[1]) in (M_BAS[:2], BAS2[:2], HAUT2[:2]) else 60
        mesh('Plafonds', CYL, (n[0], n[1], n[2] + HAUT + 50), ((r + marge) / 50, (r + marge) / 50, 1.0), material=PIERRE)
        for a, b in anneau(n, r, 140):
            mur_plein(a, b)
        lumiere(n[0], n[1], n[2] + HAUT - 120)
    for a, b, ux, uy in trimmed(pa):
        h = math.hypot(b[0] - a[0], b[1] - a[1])
        pitch = math.atan2(b[2] - a[2], h)
        ln = math.hypot(h, b[2] - a[2]) + 30
        yaw = math.degrees(math.atan2(uy, ux))
        milieu = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2)
        if au_village(*milieu):
            continue
        mesh('Plafonds', CUBE, (milieu[0], milieu[1], milieu[2] + HAUT + 52), (ln / 100, (w + 120) / 100, 1.0),
             rot(math.degrees(pitch), yaw), PIERRE)
        if h > 1500:
            lumiere(milieu[0], milieu[1], milieu[2] + HAUT - 120)
        for side in (-1, 1):
            off = side * (w / 2.0 + 30)
            mur_plein((a[0] - uy * off, a[1] + ux * off, a[2]), (b[0] - uy * off, b[1] + ux * off, b[2]))


def cage(x, y, axe, zbas, zhaut, sens=1):
    """puits d'un monte-charge ; axe = direction bas -> haut (0 : X, 1 : Y), 4 m de plateforme ; sens = -1 : la station basse est du cote positif."""
    top, bot = zhaut + HAUT, zbas - 40
    for d in (-230, 230):
        loc = (x + d, y) if axe == 1 else (x, y + d)
        mesh('Parois', CUBE, loc + ((bot + top) / 2,), ((0.4, 4.0) if axe == 1 else (4.0, 0.4)) + ((top - bot) / 100,),
             material=PIERRE)
    for d, z0, z1 in ((-215 * sens, zbas + HAUT + 50, top), (215 * sens, bot, zhaut - 100)):
        loc = (x, y + d) if axe == 1 else (x + d, y)
        mesh('Parois', CUBE, loc + ((z0 + z1) / 2,), ((5.0, 0.4) if axe == 1 else (0.4, 5.0)) + ((z1 - z0) / 100,),
             material=PIERRE)
    mesh('Plafonds', CUBE, (x, y, top + 50), (5.0, 4.6, 1.0), material=PIERRE)
    lumiere(x, y, (zbas + zhaut) / 2)


# village troglodyte : une grande caverne
ZONE[0] = 'Village'
sol(VILLAGE)
salle((V_C[0], V_C[1], 7000.0), V_R, H_VILLAGE)
for dx, dy in ((0, 0), (2200, 0), (-2200, 0), (0, 2200), (0, -2200), (1700, 1700), (-1700, -1700), (1700, -1700),
               (-1700, 1700)):
    lumiere(V_C[0] + dx, V_C[1] + dy, 7000 + H_VILLAGE - 600, 250000.0, 4500.0)
ferme(FERMES[0])
ferme([p for p in FERMES if p['name'] == 'Sortie_Ouest'][0])
ZONE[0] = 'Mines'
for pa in FERMES[1:]:
    if pa['name'] != 'Sortie_Ouest':
        ferme(pa)
salle(JEWEL, 1800.0, H_JEWEL)
for dx, dy in ((0, 0), (900, 900), (-900, -900), (900, -900), (-900, 900)):
    lumiere(JEWEL[0] + dx, JEWEL[1] + dy, JEWEL[2] + H_JEWEL - 300, 90000.0, 3000.0)
cage(M_X, M_Y, 1, 3400.0, 5800.0)
cage(PUITS2[0], PUITS2[1], 0, 1200.0, 3400.0, sens=-1)


# ---------------------------------------------------------------- gameplay
def fontaine(label, fid, loc):
    fo = bp('/Game/Systems/Save/BP_Fountain_Actor', loc, label, ZONE[0] + '/Gameplay')
    for c in fo.get_components_by_class(unreal.ActorComponent):
        if 'FountainComponent' in c.get_class().get_name():
            c.set_editor_property('FountainID', fid)
    return fo


def pose(nom, x, y, z, h, yaw=0.0, collide=True):
    """prop V2 pose sur un sol plat, mis a la hauteur h."""
    m = unreal.load_asset('/Game/Art/_V2/Props/SM_Prop_%s_V2' % nom)
    bb = m.get_bounding_box()
    k = h / (bb.max.z - bb.min.z)
    mesh('Decor', m, (x, y, z - bb.min.z * k - 5), (k, k, k), rot(0, yaw), collide=collide)


def repere(label, loc, size=90.0):
    range_(text(label, loc, size), 'Reperes')


ZONE[0] = 'Village'
Z = 7000.0
fontaine('F5_Village', 'Fountain_C2_Village', (60500, 13400, Z))
for x, y, yaw in ((59200, 16400, 10), (61300, 16900, -15), (63200, 15900, 35), (58800, 11600, -30), (63000, 12900, 20)):
    mesh('Maisons', CUBE, (x, y, Z + 200), (7, 6, 4), rot(0, yaw), PIERRE)
    mesh('Maisons', CUBE, (x, y, Z + 430), (8, 7, 0.6), rot(0, yaw), TERRE)
# forge et arc au sud (-Y), autel de Gnome au nord (+Y)
mesh('Forge', CUBE, (62800, 11100, Z + 60), (3, 1.6, 1.2), material=TERRE)
mesh('Forge', CUBE, (63400, 10900, Z + 250), (1.6, 1.6, 5), material=PIERRE)
pose('Brasero', 62400, 11100, Z, 160)
pose('Caisse', 63000, 11800, Z, 100)
repere('Forge (PNJ a venir)', (62800, 11300, Z + 300))
pose('Tonneau', 61900, 11300, Z, 100)
repere('Arc (test)', (61900, 11300, Z + 180), 70)
repere('Village des Gnomes', (58200, 14000, Z + 450), 140)
repere('Mines', (64600, 14000, Z + 450), 140)

# sortie ouest : porte scellee tant que le Jewel vit (BossID a porter par le futur BP du Jewel)
_p = shortcut('Sortie_Ouest_Porte', 'Shortcut_C2_Village_SortieOuest', (61000, 9400, Z - 5), 90.0, (30, 560, HAUT),
              (0, 0, HAUT / 2), 0.0, HAUT, (0, 0, 0), 0.0, 'Ouvrir', keep=False)
_p.set_editor_property('RequiredBossID', 'Boss_Jewel')
_p.set_editor_property('LockedMessage', unreal.Text("La sortie est scellee tant que le Jewel retient la montagne."))
range_(_p, 'Gameplay')
repere('Vers le volcan (scelle)', (61000, 9800, Z + 450))
for x, y, yaw in ((59200, 12300, 60), (63000, 16700, -40)):
    mesh('Maisons', CUBE, (x, y, Z + 200), (6, 5, 4), rot(0, yaw), PIERRE)
ZONE[0] = 'Mines'
# ascenseur du boss : on le prend en haut, il DESCEND vers la salle du Jewel
range_(lift('Mines_Ascenseur_Jewel', 'Shortcut_C2_Mines_Ascenseur', (PUITS2[0], PUITS2[1], 3400.0),
            (PUITS2[0], PUITS2[1], 1200.0), 300.0, 'Actionner', "L'ascenseur se commande d'en haut."), 'Gameplay')
# Jewel (meche existante agrandie, sans BP) et Colosse : reperes
_j = spawn(unreal.SkeletalMeshActor, (JEWEL[0] + 500, JEWEL[1], JEWEL[2]), rot(0, 90))
_sk = [str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(
    '/Game/Art/Mobs/JewelEater', True) if str(a.asset_class_path.asset_name) == 'SkeletalMesh'][0]
_j.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset(_sk))
_j.skeletal_mesh_component.set_collision_profile_name('NoCollision')
_j.set_actor_scale3d(V(3.0, 3.0, 3.0))
_j.set_actor_label('Futur_Jewel')
range_(_j, 'Reperes')
repere('Jewel (boss a venir)', (JEWEL[0] + 500, JEWEL[1], JEWEL[2] + 700), 120)
repere('Colosse et Gnome', (JEWEL[0] + 1300, JEWEL[1], JEWEL[2] + 300), 90)
# fontaine d'arene : visible et corrompue tant que le Jewel vit (salle reutilisee bien plus tard)
_f = fontaine('F_Jewel', 'Fountain_C2_Jewel', (JEWEL[0] - 500, JEWEL[1] + 1200, JEWEL[2]))
_f.set_editor_property('RequiredBossID', 'Boss_Jewel')
_f.set_editor_property('bShowWhileLocked', True)
# raccourci 1, le grand : du fond des Mines a la salle d'entree (24 m). Acteur EN BAS : activation cote Mines
range_(lift('Mines_GrandMonteCharge', 'Shortcut_C2_Mines_GrandMonteCharge', (M_X, M_Y, 3400.0), (M_X, M_Y, 5800.0),
            600.0, 'Actionner', "Le monte-charge se commande d'en bas."), 'Gameplay')
# raccourci 2, a mi-chemin : porte ouverte depuis l'etage B, rampe directe vers l'entree (saute A et B)
_px, _py, _pz = (B3[0] + A0[0]) / 2, (B3[1] + A0[1]) / 2, (B3[2] + A0[2]) / 2
_yaw = math.degrees(math.atan2(B3[1] - A0[1], B3[0] - A0[0]))
range_(shortcut('Mines_Porte', 'Shortcut_C2_Mines_Porte', (_px, _py, _pz - 60), _yaw, (30, 520, HAUT), (0, 0, HAUT / 2),
                0.0, HAUT, (0, 0, 0), 0.0, 'Ouvrir', keep=False), 'Gameplay')
# coffre Javelot (provisoire) dans la salle basse
pose('Caisse', C2[0] - 500, C2[1] - 500, C2[2], 100)
repere('Coffre Javelot', (C2[0] - 500, C2[1] - 500, C2[2] + 200), 60)
for nom, pt, dx, dy, h in (('CharretteCassee', A1, 400, 500, 170), ('AmasPierres', A2, -300, 300, 140),
                           ('CaisseBrisee', B1, 500, 300, 90), ('Brasero', B2, -600, 500, 150),
                           ('Tonneau', C1, 300, -400, 100), ('Brasero', C3, -400, 500, 150)):
    pose(nom, pt[0] + dx, pt[1] + dy, pt[2], h, yaw=dx % 360, collide=False)

MOBS = [('Taupe', A1, (0, 0), 10), ('Blob', A1, (-300, 300), 10), ('Blob', A2, (0, 0), 10),
        ('Loup', B1, (0, 0), 11), ('Taupe', B2, (300, 0), 11), ('Taupe', B2, (-300, -300), 11), ('Loup', B2, (0, 400), 11),
        ('Loup', B3, (0, 0), 11),
        ('Blob', C1, (0, 150), 12), ('Taupe', C2, (-200, -200), 12), ('Loup', C2, (300, 300), 12),
        ('Blob', C2, (400, -300), 13), ('Taupe', C3, (200, -200), 13)]
for i, (name, n, off, lvl) in enumerate(MOBS):
    a = bp('/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint', (n[0] + off[0], n[1] + off[1], n[2] + 120),
           'Spawn_Mine_%s_%02d' % (name, i), 'Mines/Gameplay', rot(0, 180))
    a.set_editor_property('EnemyClass', EAL.load_blueprint_class('/Game/Characters/Enemies/Blueprints/BP_Enemy_' + name))
    a.set_editor_property('EnemyLevel', lvl)

for label, loc, scale in (('NavBounds_Village', (56250, 14000, 7000), (93, 62, 10)),
                          ('NavBounds_Mines', (70500, 13500, 4600), (100, 60, 39))):
    ZONE[0] = 'Village' if 'Village' in label else 'Mines'
    nav = spawn(unreal.NavMeshBoundsVolume, loc)
    nav.set_actor_scale3d(V(*scale))
    nav.set_actor_label(label)
    range_(nav, 'Nav')

# ---------------------------------------------------------------- propre a chaque mode
RETIRES = []
if MODE == 'test':
    ZONE[0] = 'Village'
    mesh('Arene', CYL, (51400, 15160, 6550), (14, 14, 1.0), material=PIERRE)      # amorce de l'arene
    spawn(unreal.PlayerStart, (51300, 15160, 6700)).set_folder_path('Village/Gameplay')
    sun = spawn(unreal.DirectionalLight, (0, 0, 9000), rot(-45, 35))
    sun.light_component.set_editor_property('intensity', 2.5)
    range_(sun, 'Ciel')
    for cls in (unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog):
        a = spawn(cls, (60000, 14000, 9000))
        if cls is unreal.SkyLight:
            a.light_component.set_editor_property('real_time_capture', True)
        range_(a, 'Ciel')
else:
    # ouvrir le fond de l'arene (+X) : murets, barrieres, rochers et props C2b en travers du tunnel
    for a in list(eas.get_all_level_actors()):
        f = str(a.get_folder_path())
        if not f.startswith(('Greybox/Murs', 'Greybox/Barrieres', 'Decor/Falaises', 'Decor/Couvert', 'Decor/Paliers',
                             'Decor/V2')):
            continue
        o, e = a.get_actor_bounds(False)
        if a.actor_has_tag('PlaineDecor') or max(e.x, e.y) > 1500:      # jamais le terrain ni la montagne
            continue
        if o.x + e.x > 51750 and o.x - e.x < 55000 and o.y + e.y > 14890 and o.y - e.y < 15430 \
                and o.z + e.z > 6610 and o.z - e.z < 7200:
            RETIRES.append(a.get_actor_label())
            eas.destroy_actor(a)

    # montagne : meme generation que fusion_c2.py, avec en plus la cuvette du village
    c2b = {'unreal': unreal, 'MERGE': True, 'OFFSET': (28750.0, 2070.0, 600.0)}
    exec(bloc(C2B, None, BARRE + 'carte'), c2b)
    src = open(OUTILS + 'fusion_c2.py', encoding='utf-8').read()
    m = {'unreal': unreal, 'math': math, 'V': unreal.Vector, 'EAL': EAL, 'OFFSET': c2b['OFFSET'], 'Z0': 600.0,
         'ns': c2b, 'acts': {a.get_actor_label(): a for a in eas.get_all_level_actors()}}

    def extra(trace):                         # seule la bouche du tunnel, cote arene, est degagee
        for (a, ra), (b, rb) in zip(FERMES[0]['nodes'], FERMES[0]['nodes'][1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            for i in range(int(d / 200) + 2):
                t = min(1.0, i * 200.0 / max(d, 1.0))
                x, y, z = [a[k] + (b[k] - a[k]) * t for k in range(3)]
                if x < 53000:
                    trace.append((x, y, z, FERMES[0]['width'] / 2.0 + 550, False))

    DEDANS = [(V_C[0], V_C[1], 7000 + H_VILLAGE, V_R), (JEWEL[0], JEWEL[1], JEWEL[2] + H_JEWEL, 1800.0)]
    for pa in FERMES:
        for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            for i in range(int(d / 500) + 2):
                t = min(1.0, i * 500.0 / max(d, 1.0))
                DEDANS.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                               a[2] + (b[2] - a[2]) * t + HAUT, pa['width'] / 2.0))
        DEDANS += [(n[0], n[1], n[2] + HAUT, r) for n, r in pa['nodes']]

    def couvre(x, y, h):
        if x <= 53800:
            return h
        for cx, cy, cz, r in DEDANS:
            v = cz + 500 - max(0.0, math.hypot(x - cx, y - cy) - r - 600) * 1.2
            if v > h:
                h = v
        return h

    m['extra'] = extra
    m['couvre'] = couvre
    code = bloc(src, 'def bruit(', BARRE + 'plaine').replace('SOMMETS = [', 'extra(TRACE)\nSOMMETS = [', 1)
    assert 'return min(h, plafond)' in code
    code = code.replace('return min(h, plafond)', 'return couvre(x, y, min(h, plafond))')
    exec(code, m)

les.save_current_level()

# ---------------------------------------------------------------- verification
TROUS, BLOQUE = [], []
for pa in PATHS:
    for (a, ra), (b, rb) in zip(pa['nodes'], pa['nodes'][1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        ta, tb = min(ra, d * 0.4), min(rb, d * 0.4)

        def z_at(s):
            return a[2] + (b[2] - a[2]) * max(0.0, min(1.0, (s - ta) / (d - ta - tb)))

        for i in range(int(d / 50) + 1):
            s = i * 50.0
            for off in (-pa['width'] / 4.0, 0.0, pa['width'] / 4.0):
                x, y, z = a[0] + ux * s - uy * off, a[1] + uy * s + ux * off, z_at(s)
                hit = unreal.SystemLibrary.line_trace_single_by_profile(
                    world, V(x, y, z + 200), V(x, y, z - 300), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
                f = None if hit is None else hit.to_tuple()[4].z
                if f is None or abs(f - z) > 100:
                    TROUS.append((pa['name'], int(x), int(y), int(z), None if f is None else int(f)))
        n = int(d / 60) + 1
        for i in range(n):
            p0 = V(a[0] + ux * d * i / n, a[1] + uy * d * i / n, z_at(d * i / n) + 150)
            p1 = V(a[0] + ux * d * (i + 1) / n, a[1] + uy * d * (i + 1) / n, z_at(d * (i + 1) / n) + 150)
            hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
                world, p0, p1, 35, 90, 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
            if hit is not None and hit.to_tuple()[0]:
                who = hit.to_tuple()[9]
                BLOQUE.append((pa['name'], int(p0.x), int(p0.y), int(p0.z), who.get_actor_label() if who else '?'))
                break
RESULT = {'mode': MODE, 'acteurs': COUNT, 'retires_arene': RETIRES, 'trous': len(TROUS), 'trous_ex': TROUS[:10],
          'bloque': BLOQUE[:15]}
RESULT
