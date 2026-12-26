"""MAP-Acte1 -- assemble C2 a C5 en un seul monde (Docs/Architecture/Acte1_Assemblage.md).

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
/Game/Maps/L_Acte1_Monde (ciel, mer, volcan, Arbre Mana) + /Game/Maps/Monde/SL_* (copies decalees des regions + liaisons),
toujours chargees pour l'instant. Tout repart des cartes sources, qui ne changent pas.
RELANCE : editeur fraichement ouvert (une carte deja chargee dans la session ne peut pas etre reecrite).
Reperes : E = est, N = nord, z, en metres (UE : X = N*100, Y = E*100).
"""
import math
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAL = unreal.EditorAssetLibrary
SAVE = unreal.EditorLoadingAndSavingUtils
V = unreal.Vector
DIR = '/Game/Maps/Monde'
MONDE = '/Game/Maps/L_Acte1_Monde'
assert not les.is_in_play_in_editor()

# region : (carte source, decalage E, N, z)
REGIONS = {
    'C2': ('/Game/Maps/L_C2_Region', (0, 0, 0)),
    'C3': ('/Game/Maps/Test/L_C3_Habille', (-528, 565, 0)),
    'C4a': ('/Game/Maps/Test/L_C4a_Habille', (-588, 1138, 0)),
    'C4b': ('/Game/Maps/Test/L_C4b_Habille', (-837, 1728, 0)),
    'C5': ('/Game/Maps/Test/L_C5_Habille', (-1310, 2095, 0)),
}
# liaisons : nom, largeur (m), paroi (m), tunnel, depart (E, N, z), arrivee
LIAISONS = [
    ('L1_Tunnel', 6, 6, True, (77, 610, 70), (-86, 610, 30)),
    ('L2_Gorge', 7, 6, False, (-238, 1118, 30), (-238, 1155, 34)),
    ('L3_Descente', 7, 4, False, (-358, 1591, 40), (-358, 1752, 0)),
    ('L4_Cote', 9, 1.2, False, (-788, 2099, 0), (-842, 2152, 0)),
]
CIEL = (unreal.DirectionalLight, unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog,
        unreal.VolumetricCloud, unreal.PostProcessVolume, unreal.PlayerStart)


def U(e, n, z=0.0):
    return (n * 100.0, e * 100.0, z * 100.0)


def rot(pitch=0.0, yaw=0.0):
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)


SEGS = [(U(*a), U(*b), larg * 50.0) for _, larg, _, _, a, b in LIAISONS]


def liaison_en(x, y, marge=0.0):
    """(z du sol) si le point est sur une liaison, sinon None."""
    for a, b, hw in SEGS:
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - a[0] - t * dx, y - a[1] - t * dy) < hw + marge:
            return a[2] + t * (b[2] - a[2])
    return None


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def retaille(source, nom, f):
    """copie d'un maillage de relief avec sommets deplaces par f(x, y, z) -> (x, y, z)."""
    path = '/Game/Art/Horizon/' + nom
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        source, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    for i in range(unreal.GeometryScript_MeshQueries.get_num_vertex_i_ds(dm)):
        res = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, i)
        p = res[0] if isinstance(res, tuple) else res
        q = f(p.x, p.y, p.z)
        if q != (p.x, p.y, p.z):
            unreal.GeometryScript_MeshEdits.set_vertex_position(dm, i, V(*q), True)
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    if EAL.does_asset_exist(path):
        sm = unreal.load_asset(path)
        unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
            dm, sm, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
    else:
        unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
            dm, path, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
        sm = unreal.load_asset(path)
    sm.set_material(0, source.get_material(0))
    EAL.save_asset(path, only_if_is_dirty=False)
    return sm


CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')


def boite(centre, taille, yaw=0.0, pitch=0.0, mat=None, dossier='Liaisons', cache=False, collide=True, label=None):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(*centre), rot(pitch, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(CUBE)
    a.set_actor_scale3d(V(*[t / 100.0 for t in taille]))
    if mat:
        c.set_material(0, mat)
    c.set_collision_profile_name('BlockAll' if collide else 'NoCollision')
    if cache:
        c.set_visibility(False)
        c.set_editor_property('cast_shadow', False)
    a.set_folder_path(dossier)
    if label:
        a.set_actor_label(label)
    return a


def ouvrir():
    """decoupe les murs / barrieres (cubes) qui barrent une liaison."""
    coupes = 0
    for a in list(eas.get_all_level_actors()):
        f = str(a.get_folder_path())
        if not isinstance(a, unreal.StaticMeshActor) or not any(k in f for k in ('Murs', 'Barrieres', 'Parois')):
            continue
        c = a.static_mesh_component
        if c.static_mesh != CUBE:
            continue
        p, s, r = a.get_actor_location(), a.get_actor_scale3d(), a.get_actor_rotation()
        ux, uy = math.cos(math.radians(r.yaw)), math.sin(math.radians(r.yaw))
        lg = s.x * 100
        n = max(2, int(lg / 40))
        libre = []
        for i in range(n):
            d = -lg / 2 + (i + 0.5) * lg / n
            z = None
            for off in (-s.y * 50, 0.0, s.y * 50):
                z = liaison_en(p.x + ux * d - uy * off, p.y + uy * d + ux * off, -15.0)
                if z is not None:
                    break
            libre.append(z is not None and p.z - s.z * 50 < z + 400 and p.z + s.z * 50 > z + 20)
        if not any(libre):
            continue
        coupes += 1
        debut = None
        for i, pris in enumerate(libre + [True]):
            if not pris and debut is None:
                debut = i
            elif pris and debut is not None:
                l2 = (i - debut) * lg / n
                d = -lg / 2 + (debut + i) / 2.0 * lg / n
                if l2 > 30:
                    b = boite((p.x + ux * d, p.y + uy * d, p.z), (l2, s.y * 100, s.z * 100), r.yaw, r.pitch,
                              c.get_material(0), f, not c.is_visible())
                    b.set_actor_hidden_in_game(a.get_editor_property('hidden'))
                debut = None
        eas.destroy_actor(a)
    return coupes


def decale(carte_src, nom, dec, avant):
    """copie la carte dans SL_<nom>, nettoie, applique avant(), decale tout, ouvre les liaisons."""
    dst = '%s/SL_%s' % (DIR, nom)
    les.load_level(carte_src)
    assert SAVE.save_map(ues.get_editor_world(), dst)
    les.load_level(dst)
    for a in list(eas.get_all_level_actors()):
        f = str(a.get_folder_path())
        if isinstance(a, CIEL) or a.get_class().get_name() == 'RecastNavMesh' or f.split('/')[0] in ('Mer', 'Horizon'):
            eas.destroy_actor(a)
    avant()
    d = V(*U(*dec))
    if dec != (0, 0, 0):
        for a in eas.get_all_level_actors():
            if a.get_class().get_name() not in ('WorldSettings', 'Brush') and not a.get_attach_parent_actor():
                a.add_actor_world_offset(d, False, False)
    n = ouvrir()
    les.save_current_level()
    return n


def avant_region(nom, dec):
    """rogne le relief et les fonds qui debordent sur la region voisine, creuse les passages."""
    ox, oy, _ = U(*dec)
    emax = {'C3': 60.0}.get(nom, 1e9) * 100
    nmin = {'C4a': 1138.0}.get(nom, -1e9) * 100
    nmax = {'C3': 1138.0, 'C4b': 2100.0}.get(nom, 1e9) * 100

    def f(x, y, z):
        gx, gy = min(max(x + ox, nmin), nmax), min(y + oy, emax)
        zl = liaison_en(gx, gy, 250.0)
        if zl is not None and zl - 40 < z < zl + 650:
            z = zl - 40
        return (gx - ox, gy - oy, z)

    def avant():
        for a in list(eas.get_all_level_actors()):
            if not isinstance(a, unreal.StaticMeshActor):
                continue
            fo = str(a.get_folder_path())
            p = a.get_actor_location()
            if fo == 'Habillage/Terrain' and a.static_mesh_component.static_mesh != CUBE:
                sm = a.static_mesh_component.static_mesh
                a.static_mesh_component.set_static_mesh(retaille(sm, sm.get_name() + '_Acte1', f))
            elif fo == 'Fond' and nom == 'C3':
                s = a.get_actor_scale3d()
                bas = p.y - s.y * 50
                haut = min(p.y + s.y * 50, emax - oy)
                a.set_actor_location(V(p.x, (bas + haut) / 2, p.z), False, False)
                a.set_actor_scale3d(V(s.x, (haut - bas) / 100, s.z))
            elif fo.startswith('Habillage') and (p.y + oy > emax or liaison_en(p.x + ox, p.y + oy, 250.0) is not None):
                eas.destroy_actor(a)
    return avant


def avant_c2():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    porte = acts.get('Sortie_Ouest_Porte')
    if porte:                                   # le Jewel n'a pas encore de BP : porte ouvrable pour les tests
        porte.set_editor_property('RequiredBossID', 'None')
    m = acts['Montagne_Gnome']

    def f(x, y, z):                             # le flanc ouest de la montagne laisse la place a C3
        e, n = y / 100.0, x / 100.0
        k = smooth((n - 470) / 80.0) * (1 - smooth((n - 1140) / 80.0)) * (1 - smooth((e + 40) / 100.0))
        if k > 0 and z > -2000:
            z = z + (min(z, -2000.0) - z) * k
        zl = liaison_en(x, y, 450.0)
        if zl is not None and zl - 40 < z < zl + 650:
            z = zl - 40
        return (x, y, z)

    m.static_mesh_component.set_static_mesh(retaille(m.static_mesh_component.static_mesh, 'SM_Montagne_Acte1', f))


RESULT = {'murs_ouverts': {}}
if not EAL.does_directory_exist(DIR):
    EAL.make_directory(DIR)
# quitter tout monde qui contiendrait deja les sous-niveaux avant de les reecrire
les.load_level('/Game/Maps/L_C2_Region')
for nom, (src, dec) in REGIONS.items():
    RESULT['murs_ouverts'][nom] = decale(src, nom, dec, avant_c2 if nom == 'C2' else avant_region(nom, dec))

# ---------------------------------------------------------------- liaisons
dst = DIR + '/SL_Liaisons'
if not les.new_level(dst):
    les.load_level(dst)
    for a in list(eas.get_all_level_actors()):
        if a.get_class().get_name() not in ('WorldSettings', 'Brush'):
            eas.destroy_actor(a)
ROCHE = {n: unreal.load_asset('/Game/Art/Ground/MI_' + n) for n in
         ('Peau_Basalte', 'Peau_Ocre', 'Peau_Gres', 'Sol_Cendre', 'Sol_Ocre', 'Sol_Sable', 'Ground_Pierre')}
PEAUX = {'L1_Tunnel': ('Ground_Pierre', 'Peau_Basalte'), 'L2_Gorge': ('Sol_Cendre', 'Peau_Basalte'),
         'L3_Descente': ('Sol_Ocre', 'Peau_Ocre'), 'L4_Cote': ('Sol_Sable', 'Peau_Gres')}
for nom, larg, paroi, tunnel, da, db in LIAISONS:
    a, b = U(*da), U(*db)
    sol, roche = (ROCHE[k] for k in PEAUX[nom])
    h = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
    yaw = math.degrees(math.atan2(uy, ux))
    pitch = math.atan2(b[2] - a[2], h)
    ln = math.hypot(h, b[2] - a[2])
    mil = [(a[k] + b[k]) / 2 for k in range(3)]
    w = larg * 100.0
    boite((mil[0] + ux * math.sin(pitch) * 50, mil[1] + uy * math.sin(pitch) * 50, mil[2] - math.cos(pitch) * 50 - 2),
          (ln + 60, w, 100), yaw, math.degrees(pitch), sol, label=nom + '_Sol')
    n = max(1, int(math.ceil(h / 250.0)))
    for i in range(n):
        t = (i + 0.5) / n
        p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
        for side in (-1, 1):
            x, y = p[0] - uy * side * (w / 2 + 30), p[1] + ux * side * (w / 2 + 30)
            haut = paroi * 100.0
            bas = p[2] - (150 if tunnel else 400)
            boite((x, y, (bas + p[2] + haut) / 2), (h / n + 20, 60, p[2] + haut - bas), yaw, 0, roche)
            if paroi < 6:
                boite((x, y, p[2] + (paroi * 100 + 800) / 2), (h / n + 20, 20, 800 - paroi * 100), yaw, cache=True)
    if tunnel:
        boite((mil[0], mil[1], mil[2] + paroi * 100 + 50), (ln + 60, w + 120, 100), yaw, math.degrees(pitch), roche,
              label=nom + '_Voute')
        for i in range(int(h / 1800) + 1):
            t = (i + 0.5) / (int(h / 1800) + 1)
            li = eas.spawn_actor_from_class(unreal.PointLight, V(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                                                                 a[2] + (b[2] - a[2]) * t + 450), rot())
            c = li.point_light_component
            c.set_editor_property('intensity', 30000.0)
            c.set_editor_property('attenuation_radius', 2200.0)
            c.set_light_color(unreal.LinearColor(1.0, 0.6, 0.25))
            li.set_folder_path('Liaisons')
    nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, V(mil[0], mil[1], mil[2] + 200), rot(0, yaw))
    nav.set_actor_scale3d(V((h + 400) / 200.0, (w + 400) / 200.0, abs(b[2] - a[2]) / 200.0 + 4))
    nav.set_folder_path('Liaisons')
les.save_current_level()

# ---------------------------------------------------------------- monde
les.load_level('/Game/Maps/L_C2_Region')
assert SAVE.save_map(ues.get_editor_world(), MONDE)
les.load_level(MONDE)
for a in list(eas.get_all_level_actors()):
    if not isinstance(a, CIEL) and a.get_class().get_name() not in ('WorldSettings', 'Brush'):
        eas.destroy_actor(a)
mer = unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Mer')
# mer a l'ouest de la cote : une bande par tranche de nord (n0, n1, est de la cote)
for n0, n1, cote in ((-600, 565, -330), (565, 1138, -436), (1138, 1728, -590), (1728, 2095, -804), (2095, 3000, -1212)):
    boite(U((-4000 + cote) / 2, (n0 + n1) / 2, -2.0), ((n1 - n0) * 100, (cote + 4000) * 100, 100), mat=mer,
          dossier='Horizon', collide=False, label='Mer_%d' % n0)


def decor(mesh, e, n, z, s, mat, label, pitch=0.0, yaw=0.0):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(*U(e, n, z)), rot(pitch, yaw))
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/' + mesh))
    c.set_material(0, unreal.load_asset(mat))
    c.set_collision_profile_name('NoCollision')
    c.set_editor_property('cast_shadow', False)
    a.set_actor_scale3d(V(*s))
    a.set_folder_path('Horizon')
    a.set_actor_label(label)


decor('Cone', 520, 1420, 160, (700, 700, 380), '/Game/Art/Ground/MI_Peau_Basalte', 'Volcan')
decor('Sphere', 520, 1420, 345, (60, 60, 36), '/Game/Maps/Test/GB_Materials/MI_GB_Lave', 'Volcan_Lave')
TRONC = '/Game/Maps/Test/GB_Materials/MI_GB_ManaTronc'
decor('Cylinder', -700, 5200, 190, (90, 90, 380), TRONC, 'Arbre_Mana')
for i, (dx, z, ang) in enumerate(((-90, 400, 40), (95, 430, -38), (-45, 500, 20), (30, 520, -12))):
    decor('Cylinder', -700 + dx, 5200, z, (30, 30, 230), TRONC, 'Arbre_Branche_%d' % i, ang, 90)
for i, (dx, z, s) in enumerate(((-180, 500, 150), (175, 520, 120), (-70, 600, 130), (60, 610, 90))):
    decor('Sphere', -700 + dx, 5200, z, (s * 1.4, s, s * 0.6), '/Game/Maps/Test/GB_Materials/MI_GB_ManaFeuilles',
          'Arbre_Feuillage_%d' % i)

for nom in list(REGIONS) + ['Liaisons']:
    st = unreal.EditorLevelUtils.add_level_to_world(ues.get_editor_world(), '%s/SL_%s' % (DIR, nom),
                                                    unreal.LevelStreamingAlwaysLoaded)
    assert st, nom
les.set_current_level_by_name('L_Acte1_Monde')
unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), 'RebuildNavigation')
les.save_all_dirty_levels()

# ---------------------------------------------------------------- verification
world = ues.get_editor_world()


def parcours(nom, a, b, larg):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    pb = []
    for i in range(int(d / 80) + 1):
        t = i * 80.0 / d
        x, y, z = [a[k] + (b[k] - a[k]) * t for k in range(3)]
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world, V(x, y, z + 200), V(x, y, z - 300), 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
        f = None if hit is None else hit.to_tuple()[4].z
        if f is None or abs(f - z) > 90:
            pb.append((nom, 'sol', int(x), int(y), int(z), None if f is None else int(f)))
    n = int(d / 100) + 1
    for i in range(n):
        p0 = V(*[a[k] + (b[k] - a[k]) * i / n for k in range(3)])
        p1 = V(*[a[k] + (b[k] - a[k]) * (i + 1) / n for k in range(3)])
        p0.z, p1.z = p0.z + 160, p1.z + 160
        hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
            world, p0, p1, 35, 90, 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
        if hit is not None and hit.to_tuple()[0]:
            who = hit.to_tuple()[9]
            pb.append((nom, 'bloque', int(p0.x), int(p0.y), who.get_actor_label() if who else '?'))
            break
    return pb


PB = []
for nom, larg, _, _, a, b in LIAISONS:
    a, b = U(*a), U(*b)
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    u = [(b[k] - a[k]) / d for k in range(2)]
    PB += parcours(nom, a, b, larg)
    # 6 m au-dela de chaque bout, a plat : le raccord avec la region est ouvert
    PB += parcours(nom + '_entree', (a[0] - u[0] * 600, a[1] - u[1] * 600, a[2]), a, larg)
    PB += parcours(nom + '_sortie', b, (b[0] + u[0] * 600, b[1] + u[1] * 600, b[2]), larg)
RESULT['problemes'] = PB[:20]
RESULT['nb_problemes'] = len(PB)
RESULT
