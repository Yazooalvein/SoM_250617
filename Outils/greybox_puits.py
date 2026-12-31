"""MAP-Mines -- greybox "La mine devoree" : puits, spirale de galeries (paliers A, B, C), avancee qui cede, antre.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
(Re)cree /Game/Maps/Test/L_Test_Puits, seule, puis verifie sols et passage. Aucune autre carte n'est touchee.
Coordonnees : centre du puits en (0, 0), sol de l'antre a z = 0, balcon d'arrivee a z = 5800 (cm).
Angles en degres, cumules le long de la spirale.
"""
import math
import unreal

TEST_MAP = '/Game/Maps/Test/L_Test_Puits'
C2B = open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Outils/greybox_c2b.py',
           encoding='utf-8').read()


def bloc(debut, fin):
    i = C2B.index(debut) if debut else 0
    return C2B[i:C2B.index(fin, i)]


# outils de greybox_c2b.py : spawn, rot, V, mat, mesh, text, CUBE, PIERRE, TERRE, les, eas, ues
exec(bloc(None, '# ---------------------------------------------------------------- trace des chemins'))
exec(bloc('def mat(n):', 'def trimmed(pa):'))
MAP = TEST_MAP

PAS = 7.5
FIN_C, FIN = 810.0, 817.5
H = 700.0               # hauteur des galeries
LARGEUR = 800.0
R_PUITS = 1770.0        # paroi du puits et de l'antre
R_BALCON = 1215.0       # bord des balcons
HAUT_PUITS = 5800.0 + H

# balcons : (debut, fin, muret)
BALCONS = [(7.5, 30.0, True), (105.0, 127.5, False), (195.0, 217.5, True),
           (277.5, 300.0, True), (375.0, 397.5, False), (465.0, 487.5, True),
           (555.0, 577.5, True), (645.0, 667.5, False), (735.0, 757.5, True),
           (802.5, 817.5, False)]                       # acces a l'avancee au-dessus de l'antre
PASSERELLE = (288.75, 476.25)
STATION_HAUTE, STATION_BASSE = (15.0, 37.5), (742.5, 757.5)
LIFT_T, LIFT_R = 746.25, 980.0
TROUS_ANTRE = (60.0, 105.0, 150.0, 240.0, 285.0, 330.0)
FAILLE = 15.0


def z_de(t):
    if t <= FIN_C:
        i = min(2, int(t // 270))
        return 5800.0 - 1200.0 * i - 1200.0 * max(0.0, t - 270 * i - 30) / 240.0
    return 2200.0


def r_de(t):
    return 2200.0


def pt(t, r, z):
    a = math.radians(t)
    return (r * math.cos(a), r * math.sin(a), z)


def dalle(folder, t0, t1, r, r_bord, largeur, dz, material, ep=100.0, zf=None):
    """dalle inclinee suivant la spirale ; dz = decalage de sa face superieure par rapport au sol."""
    zf = zf or z_de
    a, b = pt(t0, r, zf(t0) + dz), pt(t1, r, zf(t1) + dz)
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    pitch = math.atan2(b[2] - a[2], h)
    yaw = math.atan2(b[1] - a[1], b[0] - a[0])
    ln = math.radians(t1 - t0) * r_bord / math.cos(pitch) + 10
    c = ((a[0] + b[0]) / 2 + math.cos(yaw) * math.sin(pitch) * ep / 2,
         (a[1] + b[1]) / 2 + math.sin(yaw) * math.sin(pitch) * ep / 2,
         (a[2] + b[2]) / 2 - math.cos(pitch) * ep / 2)
    return mesh(folder, CUBE, c, (ln / 100, largeur / 100, ep / 100),
                rot(math.degrees(pitch), math.degrees(yaw)), material)


def paroi(folder, t0, t1, r, bas, haut, material=PIERRE, ep=60.0):
    """pan vertical courbe entre deux angles."""
    if haut - bas < 10:
        return
    a, b = pt(t0, r, 0), pt(t1, r, 0)
    ln = math.hypot(b[0] - a[0], b[1] - a[1]) + 15
    yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    mesh(folder, CUBE, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (bas + haut) / 2),
         (ln / 100, ep / 100, (haut - bas) / 100), rot(0, yaw), material)


def boite(folder, t, r0, r1, z0, z1, largeur, material=PIERRE):
    """boite orientee vers le centre : de r0 a r1 selon le rayon."""
    c = pt(t, (r0 + r1) / 2, (z0 + z1) / 2)
    return mesh(folder, CUBE, c, ((r1 - r0) / 100, largeur / 100, (z1 - z0) / 100), rot(0, t), material)


def lumiere(loc, force, portee, couleur=(1.0, 0.6, 0.25)):
    li = spawn(unreal.PointLight, loc)
    c = li.point_light_component
    c.set_editor_property('intensity', force)
    c.set_editor_property('attenuation_radius', portee)
    c.set_editor_property('cast_shadows', False)
    c.set_light_color(unreal.LinearColor(*couleur))
    li.set_folder_path('Lumieres')


def repere(label, loc, size=90.0, yaw=0.0):
    text(label, loc, size, yaw)


def dans(t, a, b):
    return a - 0.1 <= t <= b + 0.1


# ---------------------------------------------------------------- carte
assert not les.is_in_play_in_editor()
assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'carte ouverte non sauvegardee'
if EAL.does_asset_exist(TEST_MAP):
    les.load_level(TEST_MAP)
    for a in list(eas.get_all_level_actors()):
        if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
            eas.destroy_actor(a)
else:
    assert les.new_level(TEST_MAP)
world = ues.get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode',
                                               EAL.load_blueprint_class('/Game/Core/BP_SoM_GameMode'))

# ---------------------------------------------------------------- spirale
N = int(FIN / PAS)
for k in range(N):
    t0, t1 = k * PAS, (k + 1) * PAS
    tm = (t0 + t1) / 2
    r = r_de(tm)
    zmin, zmax = z_de(t1), z_de(t0)
    nom = 'A' if tm < 270 else 'B' if tm < 540 else 'C'
    ext = r + LARGEUR / 2 + 30
    dalle('Spirale/' + nom, t0, t1, r, r + LARGEUR / 2, LARGEUR + 60, 0.0, TERRE)
    dalle('Plafonds/' + nom, t0, t1, r, ext + 30, LARGEUR + 120, H + 100.0, PIERRE)
    if not dans(tm, 0.0, 15.0) and not dans(tm, 277.5, 292.5):                    # entree, rampe R1
        paroi('Spirale/' + nom, t0, t1, ext, zmin - 100, zmax + H + 60)
    for muret_t0, muret_t1, muret in BALCONS:
        if dans(tm, muret_t0, muret_t1):
            dalle('Balcons/' + nom, t0, t1, (R_BALCON - 15 + 1800) / 2, 1800.0, 1815 - R_BALCON, 0.0, TERRE)
            coupe = any(dans(e, t0, t1) for e in PASSERELLE)
            if muret and not coupe and not dans(tm, *STATION_HAUTE) and not dans(tm, *STATION_BASSE):
                paroi('Balcons/' + nom, t0, t1, R_BALCON, zmin - 40, (zmin + zmax) / 2 + 90, ep=40.0)

# ---------------------------------------------------------------- paroi du puits (et de l'antre)
for k in range(int(360 / PAS)):
    a0 = k * PAS
    am = a0 + PAS / 2
    # ouvertures a cet angle : (bas, haut)
    vides = []
    for tour in range(3):
        t = am + 360 * tour
        if t > FIN:
            continue
        z0, z1 = z_de(t + PAS / 2), z_de(t - PAS / 2)
        if any(dans(t, b0, b1) for b0, b1, _ in BALCONS):
            vides.append((z0, z1 + H))
    if any(abs((am - a + 180) % 360 - 180) < 8 for a in TROUS_ANTRE):
        vides.append((0.0, 550.0))
    if abs((am - FAILLE + 180) % 360 - 180) < PAS / 2 + 0.1:
        vides.append((0.0, 350.0))
    z = -100.0
    for bas, haut in sorted(vides) + [(HAUT_PUITS, HAUT_PUITS)]:
        paroi('Puits', a0, a0 + PAS, R_PUITS, z, bas)
        z = max(z, haut)

# fond de galerie (depart et arrivee) et couloir d'entree
boite('Spirale/A', -1.0, R_PUITS, 2630.0, 5700.0, 5800.0 + H, 60)
boite('Spirale/C', FIN + 1.0, R_PUITS, 2630.0, 2100.0, 2200.0 + H, 60)
boite('Entree', 7.5, 2600.0, 4200.0, 5700.0, 5800.0, 600, TERRE)
boite('Entree', 7.5, 2600.0, 4200.0, 5800.0 + H, 5900.0 + H, 600)
for cote in (-1, 1):
    a = math.radians(7.5)
    d = cote * 300.0
    for r0, r1 in (((2600, 4200),) if cote > 0 else ((2600, 2930), (3470, 4200))):
        m = (r0 + r1) / 2
        c = (m * math.cos(a) - d * math.sin(a), m * math.sin(a) + d * math.cos(a), 5800 + H / 2)
        mesh('Entree', CUBE, c, ((r1 - r0) / 100, 0.6, (H + 200) / 100), rot(0, 7.5), PIERRE)
boite('Entree', 7.5, 4200.0, 4260.0, 5700.0, 5900.0 + H, 660)

# ---------------------------------------------------------------- antre
mesh('Antre', CYL, (0, 0, -60), (36.0, 36.0, 1.0), material=TERRE)
for a in TROUS_ANTRE:
    boite('Antre/Trous', a, 1740.0, 2200.0, -100.0, 0.0, 560, TERRE)
    boite('Antre/Trous', a, 2200.0, 2260.0, 0.0, 600.0, 620)
    boite('Antre/Trous', a, 1760.0, 2200.0, 550.0, 620.0, 620)
    for cote in (-1, 1):
        r = math.radians(a)
        d = cote * 290.0
        c = (1980 * math.cos(r) - d * math.sin(r), 1980 * math.sin(r) + d * math.cos(r), 300)
        mesh('Antre/Trous', CUBE, c, (4.6, 0.6, 6.0), rot(0, a), PIERRE)
    repere('Trou du Jewel', pt(a, 1650, 620), 60, a + 180)
# tas de sable sous l'avancee : BP_FallDamageComponent ignore la hauteur au-dessus d'un acteur 'AmortiChute'
tas = mesh('Antre/Sable', CYL, pt(90, 950, -5), (11.0, 11.0, 0.4), material=mat('MI_Ground_Sable') or TERRE)
tas.tags = ['AmortiChute']
repere('Sable', pt(90, 950, 260), 70, 270)
# faille du Colosse : 150 cm de large, 500 de profond
boite('Antre/Faille', FAILLE, 1740.0, 2300.0, -100.0, 0.0, 170, TERRE)
boite('Antre/Faille', FAILLE, 2300.0, 2360.0, 0.0, 350.0, 200)
boite('Antre/Faille', FAILLE, 1760.0, 2300.0, 350.0, 420.0, 240)
for cote in (-1, 1):
    r = math.radians(FAILLE)
    d = cote * 105.0
    c = (2030 * math.cos(r) - d * math.sin(r), 2030 * math.sin(r) + d * math.cos(r), 175)
    mesh('Antre/Faille', CUBE, c, (5.6, 0.6, 3.5), rot(0, FAILLE), PIERRE)
repere('Colosse', pt(FAILLE, 1650, 420), 80, FAILLE + 180)

# ---------------------------------------------------------------- passerelle (etage B)
a = PONT_A = pt(PASSERELLE[0], R_BALCON, z_de(PASSERELLE[0]))
b = PONT_B = pt(PASSERELLE[1], R_BALCON, z_de(PASSERELLE[1]))
h = math.hypot(b[0] - a[0], b[1] - a[1])
pitch = math.atan2(b[2] - a[2], h)
yaw = math.atan2(b[1] - a[1], b[0] - a[0])
mesh('Passerelle', CUBE, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 - 20),
     (math.hypot(h, b[2] - a[2]) / 100 + 0.6, 3.0, 0.4), rot(math.degrees(pitch), math.degrees(yaw)), TERRE)

# plafond du puits
mesh('Plafonds/Puits', CYL, (0, 0, HAUT_PUITS + 50), (36.0, 36.0, 1.0), material=PIERRE)

# ---------------------------------------------------------------- reperes, Jewel, lumieres
for label, t in (('Palier A', 15), ('Mur creve (Jewel)', 180), ('Palier B', 285), ('Passerelle : le Jewel la casse', 300),
                 ('Coffre du fouet', 420), ('Palier C', 555), ('R2 : monte-charge', 780), ('Avancee', 806)):
    repere(label, pt(t, r_de(t), z_de(t) + 350), 70, t - 90)
boite('Reperes/Coffre', 420.0, 2480.0, 2580.0, z_de(420), z_de(420) + 90, 130, TERRE)

j = spawn(unreal.SkeletalMeshActor, (-500.0, 0.0, 0.0), rot(0, 90))
sk = [str(x.package_name) for x in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(
    '/Game/Art/Mobs/JewelEater', True) if str(x.asset_class_path.asset_name) == 'SkeletalMesh'][0]
j.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset(sk))
j.skeletal_mesh_component.set_collision_profile_name('NoCollision')
j.set_actor_scale3d(V(3.6, 3.6, 3.6))
j.set_actor_label('Futur_Jewel')
j.set_folder_path('Reperes')

for k in range(int(FIN / 45) + 1):
    t = 15 + 45 * k
    if t < FIN:
        lumiere(pt(t, r_de(t), z_de(t) + 520), 25000.0, 1800.0)
lumiere(pt(7.5, 3400, 6300), 25000.0, 1800.0)
for z in (1600, 3000, 4400, 5800):
    lumiere((0, 0, z), 150000.0, 3500.0, (0.75, 0.65, 1.0))
for a in (45, 135, 225, 315):
    lumiere(pt(a, 1100, 500), 40000.0, 2000.0, (0.7, 0.3, 1.0))

def z_rampe(t):
    return 4600.0 + 1200.0 * max(0.0, min(1.0, (t - 292.5) / 60.0))


boite('R1', 285.0, 2550.0, 3450.0, 4500.0, 4600.0, 500, TERRE)
boite('R1', 285.0, 2630.0, 2920.0, 5300.0, 5400.0, 620)
for cote in (-1, 1):
    a = math.radians(285.0)
    d = cote * 280.0
    c = (2780 * math.cos(a) - d * math.sin(a), 2780 * math.sin(a) + d * math.cos(a), 4950)
    mesh('R1', CUBE, c, (3.4, 0.6, 9.0), rot(0, 285), PIERRE)
boite('R1', 280.5, 2920.0, 3480.0, 4500.0, 5400.0, 60)
paroi('R1', 280.5, 285.0, 3480.0, 4500.0, 5400.0)
boite('R1', 282.5, 2630.0, 3510.0, 5300.0, 5400.0, 420)
for k in range(11):
    t0, t1 = 285.0 + k * PAS, 285.0 + (k + 1) * PAS
    tm = (t0 + t1) / 2
    zmin, zmax = z_rampe(t0), z_rampe(t1)
    dalle('R1', t0, t1, 3200.0, 3450.0, 520.0, 0.0, TERRE, zf=z_rampe)
    dalle('R1', t0, t1, 3200.0, 3510.0, 620.0, H + 100.0, PIERRE, zf=z_rampe)
    if t1 <= 360.0:                                        # au-dela : debouche dans le couloir d'entree
        paroi('R1', t0, t1, 3480.0, zmin - 100, zmax + H + 60)
        if not dans(tm, 277.5, 292.5):
            paroi('R1', t0, t1, 2920.0, zmin - 100, zmax + H + 60)
for r in (2920.0, 3480.0):                                 # raccord avec le mur du couloir d'entree
    paroi('R1', 360.0, 363.0, r, 5700.0, 6500.0)
for t in (300, 340):
    lumiere(pt(t, 3200, z_rampe(t) + 520), 25000.0, 1800.0)

# R1 : porte ouvrable seulement depuis la galerie (face avant = vers le puits)
for nom in ('def bp(path_, loc, label, folder, r=None):', 'def shortcut(', 'def lift('):
    fin = {'def bp(path_, loc, label, folder, r=None):': 'def shortcut(', 'def shortcut(': 'def ramp(',
           'def lift(': "lift('R2"}[nom]
    exec(bloc(nom, fin))
shortcut('R1_Porte', 'Shortcut_Puits_Porte', pt(285.0, 2800.0, 4595.0), 105.0, (30, 500, H), (0, 0, H / 2), 0.0,
         H, (0, 0, 0), 0.0, 'Ouvrir', keep=False).get_editor_property('DoorMesh').set_material(0, TERRE)
# R2 : monte-charge, origine EN BAS (activation cote mine)
r2 = lift('R2_MonteCharge', 'Shortcut_Puits_MonteCharge', pt(LIFT_T, LIFT_R, z_de(LIFT_T)),
          pt(LIFT_T, LIFT_R, 5800.0), 500.0, 'Actionner', "Le monte-charge se commande d'en bas.")
r2.set_actor_rotation(rot(0, LIFT_T % 360), False)
r2.set_editor_property('TravelOffset', V(0, 0, 5800.0 - z_de(LIFT_T)))

MOBS = (('Taupe', 90, 10), ('Taupe', 150, 10), ('Blob', 235, 10),
        ('Loup', 330, 11), ('Blob', 405, 11), ('Loup', 435, 11), ('Taupe', 510, 11),
        ('Blob', 590, 12), ('Taupe', 630, 12), ('Loup', 690, 12), ('Taupe', 705, 12), ('Blob', 790, 13))
for i, (nom, t, niveau) in enumerate(MOBS):
    s = bp('/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint', pt(t, r_de(t), z_de(t) + 120),
           'Spawn_Puits_%s_%02d' % (nom, i), 'Gameplay/Mobs', rot(0, t - 90))
    s.set_editor_property('EnemyClass', EAL.load_blueprint_class('/Game/Characters/Enemies/Blueprints/BP_Enemy_' + nom))
    s.set_editor_property('EnemyLevel', niveau)
nav = spawn(unreal.NavMeshBoundsVolume, (0, 0, 3300))
nav.set_actor_scale3d(V(45, 45, 36))
nav.set_folder_path('Gameplay')

# R3 : de l'antre au balcon d'arrivee, debloque a la mort du Jewel (origine EN BAS)
R3_T = 340.0
for k in range(5):                                         # passerelle plate jusqu'au balcon d'arrivee
    dalle('Balcons/R3', 330.0 + k * PAS, 330.0 + (k + 1) * PAS, 1490.0, 1800.0, 620.0, 0.0, TERRE,
          zf=lambda t: 5800.0)
r3 = lift('R3_SortieAntre', 'Shortcut_Puits_SortieAntre', pt(R3_T, LIFT_R, 0.0), pt(R3_T, LIFT_R, 5800.0), 800.0,
          'Actionner', "Le monte-charge se commande d'en bas.")
r3.set_actor_rotation(rot(0, R3_T), False)
r3.set_editor_property('TravelOffset', V(0, 0, 5800.0))
r3.set_editor_property('RequiredBossID', 'Boss_Jewel')
r3.set_editor_property('LockedMessage', unreal.Text('Le mecanisme reste bloque tant que le Jewel vit.'))

spawn(unreal.PlayerStart, pt(7.5, 3600, 5900), rot(0, 187.5)).set_folder_path('Gameplay')
sun = spawn(unreal.DirectionalLight, (0, 0, 9000), rot(-45, 35))
sun.light_component.set_editor_property('intensity', 2.5)
sun.set_folder_path('Ciel')
for cls in (unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog):
    s = spawn(cls, (0, 0, 9000))
    if cls is unreal.SkyLight:
        s.light_component.set_editor_property('real_time_capture', True)
    s.set_folder_path('Ciel')

unreal.SystemLibrary.execute_console_command(world, 'RebuildNavigation')   # sinon aucun navmesh sur une carte neuve
les.save_current_level()

# ---------------------------------------------------------------- verification
TROUS, BLOQUE = [], []


def controle(nom, points):
    """sol sous chaque point, puis passage d'une capsule du heros de proche en proche."""
    for p in points:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world, V(p[0], p[1], p[2] + 200), V(p[0], p[1], p[2] - 300), 'Pawn', False, [],
            unreal.DrawDebugTrace.NONE, True)
        f = None if hit is None else hit.to_tuple()[4].z
        if f is None or abs(f - p[2]) > 60:
            TROUS.append((nom, [int(v) for v in p], None if f is None else int(f)))
    for p, q in zip(points, points[1:]):
        hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
            world, V(p[0], p[1], p[2] + 150), V(q[0], q[1], q[2] + 150), 35, 90, 'Pawn', False, [],
            unreal.DrawDebugTrace.NONE, True)
        if hit is not None and hit.to_tuple()[0]:
            who = hit.to_tuple()[9]
            BLOQUE.append((nom, [int(v) for v in p], who.get_actor_label() if who else '?'))


for off in (-200.0, 0.0, 200.0):
    controle('spirale', [pt(i * 2.5, r_de(i * 2.5) + off, z_de(i * 2.5)) for i in range(2, int((FIN - 5) / 2.5))])
controle('entree', [pt(7.5, r, 5800) for r in range(4100, 2200, -100)])
controle('antre', [pt(202.5, r, 0) for r in range(1650, 400, -100)])
controle('passerelle', [tuple(PONT_A[k] + (PONT_B[k] - PONT_A[k]) * i / 30.0 for k in range(3)) for i in range(31)])
for i, (t0, t1, _) in enumerate(BALCONS):
    tm = (t0 + t1) / 2
    controle('balcon %d' % i, [pt(tm, r, z_de(tm)) for r in range(2200, 1250, -100)])
controle('rampe', [pt(285 + i * 2.5, 3200, z_rampe(285 + i * 2.5)) for i in range(34)])
controle('porte', [pt(285, r, 4600) for r in range(2300, 3200, 100)])
BLOQUE = [x for x in BLOQUE if x[2] != 'R1_Porte']
colonne = []
for dr in (-190.0, 0.0, 190.0):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(*pt(LIFT_T, LIFT_R + dr, 5750)), V(*pt(LIFT_T, LIFT_R + dr, z_de(LIFT_T) + 100)), 'Pawn', False,
        [r2], unreal.DrawDebugTrace.NONE, True)
    if hit is not None and hit.to_tuple()[0]:
        colonne.append(hit.to_tuple()[9].get_actor_label())
controle('passerelle R3', [pt(t, 1500, 5800) for t in (367.5, 360, 352.5, 345, 340, 332)])
for dr in (-190.0, 0.0, 190.0):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(*pt(R3_T, LIFT_R + dr, 5750)), V(*pt(R3_T, LIFT_R + dr, 100)), 'Pawn', False, [r3],
        unreal.DrawDebugTrace.NONE, True)
    if hit is not None and hit.to_tuple()[0]:
        colonne.append('R3:' + hit.to_tuple()[9].get_actor_label())
# jours vers le vide : le volume est clos, tout rayon qui ne touche rien est un trou
FUITES = {}
yeux = [pt(t, r_de(t), z_de(t) + 170) for t in range(4, int(FIN), 8)]
yeux += [pt(t, 3200, z_rampe(t) + 170) for t in range(285, 368, 4)]
yeux += [pt(285, r, 4770) for r in range(2400, 3400, 150)]
yeux += [pt(7.5, r, 5970) for r in range(2700, 4200, 250)]
for o in yeux:
    for lacet in range(0, 360, 3):
        for site in (-30, -12, 0, 12, 30, 55):
            c = math.cos(math.radians(site))
            d = (c * math.cos(math.radians(lacet)), c * math.sin(math.radians(lacet)), math.sin(math.radians(site)))
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                world, V(*o), V(*[o[i] + d[i] * 15000 for i in range(3)]), 'Pawn', False, [],
                unreal.DrawDebugTrace.NONE, True)
            if hit is None:
                a = math.degrees(math.atan2(o[1], o[0])) % 360
                cle = (int(a // 10) * 10, int(math.hypot(o[0], o[1]) // 500) * 500, int(o[2] // 500) * 500)
                FUITES[cle] = FUITES.get(cle, 0) + 1
ext = j.get_actor_bounds(False)[1]
# ---------------------------------------------------------------- passages du Jewel
# poses APRES les controles : intacts, le mur et la dalle barrent le chemin
def debris(a):
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('can_ever_affect_navigation', False)   # sinon le navmesh reste coupe apres la casse
    return a


ANIM_COURSE = unreal.load_asset('/Game/Art/Mobs/JewelEater/A_JewelEater_Run')
BP_PASSAGE = EAL.load_blueprint_class('/Game/Systems/World/BP_JewelPassage')


def passage(label, sid, declencheur, rayon, morceaux, depart, arrivee, duree, delai, impulsion):
    b = spawn(unreal.SkeletalMeshActor, depart, rot(0, math.degrees(math.atan2(arrivee[1] - depart[1],
                                                                              arrivee[0] - depart[0])) - 90))
    c = b.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset(sk))
    c.set_collision_profile_name('NoCollision')
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.override_animation_data(ANIM_COURSE, True, True)
    b.set_actor_scale3d(V(3.0, 3.0, 3.0))
    b.set_actor_hidden_in_game(True)
    b.set_actor_label('Jewel_' + label)
    b.set_folder_path('Passages')
    p = spawn(BP_PASSAGE, declencheur)
    p.set_actor_label(label)
    p.set_folder_path('Passages')
    for k, v in (('ShortcutID', sid), ('Rayon', rayon), ('Debris', morceaux), ('Bete', b), ('BeteDepart', V(*depart)),
                 ('BeteArrivee', V(*arrivee)), ('DureeBete', duree), ('Delai', delai), ('Impulsion', V(*impulsion)),
                 ('bNePasSauver', False)):         # persiste comme en jeu ; True pour rejouer a chaque PIE
        p.set_editor_property(k, v)


# A : mur d'eboulis en travers de la galerie
z = z_de(180)
mur = [debris(boite('Passages/Mur', 180.0, 1770.0 + 215 * i, 1985.0 + 215 * i, z - 60 + 195 * j, z + 135 + 195 * j, 110))
       for i in range(4) for j in range(4)]
passage('Passage_A_Mur', 'Passage_Puits_Mur', pt(165, r_de(165), z_de(165) + 90), 450.0, mur,
        pt(186, 3600, z - 100), pt(176, 700, z - 150), 1.6, 0.6, (500.0, -700.0, 250.0))

# B : passerelle en huit troncons
for x in list(eas.get_all_level_actors()):
    if str(x.get_folder_path()) == 'Passerelle':
        eas.destroy_actor(x)
troncons = []
for i in range(8):
    c = [PONT_A[k] + (PONT_B[k] - PONT_A[k]) * (i + 0.5) / 8 for k in range(3)]
    troncons.append(debris(mesh('Passages/Passerelle', CUBE, (c[0], c[1], c[2] - 20),
                                (math.dist(PONT_A, PONT_B) / 800 + 0.04, 3.0, 0.4),
                                rot(math.degrees(pitch), math.degrees(yaw)), TERRE)))
milieu = [(PONT_A[k] + PONT_B[k]) / 2 for k in range(3)]
travers = (-math.sin(yaw), math.cos(yaw))
passage('Passage_B_Passerelle', 'Passage_Puits_Passerelle', pt(288.75, 1500, z_de(288.75) + 90), 250.0, troncons,
        (milieu[0] + travers[0] * 2000, milieu[1] + travers[1] * 2000, milieu[2] - 300),
        (milieu[0] - travers[0] * 2000, milieu[1] - travers[1] * 2000, milieu[2] - 100), 1.2, 0.45,
        (0.0, 0.0, -200.0))

# C : avancee au-dessus de l'antre ; elle cede et ne se repare pas (chute de 22 m sur le sable)
dalles = [debris(mesh('Passages/Avancee', CUBE, (-115.0 + 230 * k, 786.0 + 172 * i, 2180.0), (2.3, 1.72, 0.4),
                      material=TERRE))
          for i in range(3) for k in range(2)]
passage('Passage_C_Sol', 'Passage_Puits_Sol', pt(90, 950, 2290), 300.0, dalles,
        pt(90, 200, 700), pt(90, 1100, 1900), 0.9, 0.5, (0.0, 0.0, -300.0))

unreal.SystemLibrary.execute_console_command(world, 'RebuildNavigation')
les.save_current_level()

RESULT = {'fuites': sorted(FUITES.items(), key=lambda x: -x[1])[:30], 'fuites_total': sum(FUITES.values()), 'colonne_monte_charge': colonne, 'acteurs': len(eas.get_all_level_actors()), 'trous': len(TROUS), 'trous_ex': TROUS[:12],
          'bloque': len(BLOQUE), 'bloque_ex': BLOQUE[:12],
          'jewel_taille_cm': [int(ext.x * 2), int(ext.y * 2), int(ext.z * 2)]}
print(RESULT)
