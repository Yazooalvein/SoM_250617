"""MAP-Mantis organique (27/12/2026) -- salle de la Mante (quartz) et boyau qui remonte vers C2b.

Grotte generee comme les souterrains (fonctions relues dans organique_souterrain.py) dans le sous-niveau
SL_C2a_Mante ; les blocs de l'ancienne arene sont retires de SL_C2a (le gameplay y reste). La bouche s'ouvre dans
le relief retaille par sortie_mante.py. Relancable.
Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
"""
import math
import random
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = open(PROJ + 'Outils/organique_souterrain.py', encoding='utf-8').read()
SRC = SRC[:SRC.index("if ETAPE == 'roche':")]
_a = 'd = min(seg(e, n, a, b)[0] for a, b in zip(GOUFFRE, GOUFFRE[1:]))'
assert _a in SRC
SRC = SRC.replace(_a, 'd = min([seg(e, n, a, b)[0] for a, b in zip(GOUFFRE, GOUFFRE[1:])] or [1e9])')
ns = {'unreal': unreal, 'math': math, 'random': random, 'CIBLE': 'monde'}
exec(SRC, ns)

MONDE = '/Game/Maps/L_Monde_Acte1'
MAP = '/Game/Maps/Monde_Acte1/SL_C2a_Mante'
DIR = '/Game/Maps/Monde_Acte1/Mante'
SOL0 = -30.0
BOUCHE_N = 184.0
SALLES = {'Mante': (SOL0, 17, [(-2, 62), (20, 59), (42, 62), (45, 84), (42, 103), (30, 104), (12, 104), (0, 103),
                               (-4, 84)])}
BOYAU = [(21, 101, -30), (21, 112, -30), (34, 122, -27), (48, 136, -22), (44, 150, -17), (28, 155, -12),
         (12, 150, -8), (6, 160, -4), (14, 170, 1), (27, 174, 5), (30, 184, 6)]
GALERIES = {'Porte': ('Tunnel', 6, 8, BOYAU[:2]), 'Boyau': ('Tunnel', 7, 7, BOYAU[1:])}
ns.update(MAP=MAP, DIR=DIR, SALLES=SALLES, GALERIES=GALERIES, PUITS={}, GOUFFRE=[],
          LISSE=[(21, 104, -30, 7), (16, 102, -30, 5), (30, 184, 6, 7)],
          OUVERTURES=[(18, 42, BOUCHE_N + 0.2, 200, -2, 24)])
les, eas, EAL, V = ns['les'], ns['eas'], ns['EAL'], ns['V']
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

# ---------------------------------------------------------------- roche
RESULT = {'roche': ns['roche']()}
quartz = ns['materiau_roche']('MI_Cave_Quartz', 'Cendre', 'Basalte', (0.95, 1.05, 1.3, 1))
boyau = ns['materiau_roche']('MI_Cave_Boyau', 'Cendre', 'Basalte', (0.8, 0.78, 0.76, 1))
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('Grotte_'):
        n = a.get_actor_bounds(False)[0].x / 100.0
        a.static_mesh_component.set_material(0, quartz if n < 106 else boyau)
        a.set_folder_path('Mante/Roche')


# ---------------------------------------------------------------- decor
def U(e, n, z):
    return V(n * 100.0, e * 100.0, z * 100.0)


def mi_simple(nom, couleur, emissif):
    p = DIR + '/' + nom
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
    m = ns['AT'].create_asset(nom, DIR, unreal.Material, unreal.MaterialFactoryNew())
    MEL = ns['MEL']
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property('constant', unreal.LinearColor(*couleur))
    MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR)
    k = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 200)
    k.set_editor_property('const_b', emissif)
    MEL.connect_material_expressions(c, '', k, 'A')
    MEL.connect_material_property(k, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


QUARTZ = mi_simple('M_Cave_Quartz', (0.55, 0.8, 1.0, 1), 2.2)
CONE = unreal.load_asset('/Engine/BasicShapes/Cone')


def poser(mesh, e, n, z, dim, dossier, pitch=0.0, yaw=0.0, roll=0.0, mat=None, collide=False):
    a = eas.spawn_actor_from_object(mesh, U(e, n, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_scale3d(V(*dim))
    c = a.static_mesh_component
    if mat:
        c.set_material(0, mat)
    if not collide:
        c.set_collision_profile_name('NoCollision')
    a.set_folder_path(dossier)
    return a


def aiguilles(e, n, z, taille, seed, renverse=False):
    """grappe de quartz : une grande aiguille et des petites inclinees."""
    r = random.Random(seed)
    for i in range(6):
        h = taille * (1.0 if i == 0 else r.uniform(0.3, 0.65))
        d = 0.0 if i == 0 else taille * 0.22
        ang = r.uniform(0, 6.28)
        pente = 0.0 if i == 0 else r.uniform(15, 40)
        poser(CONE, e + math.cos(ang) * d, n + math.sin(ang) * d, z + (-h * 0.4 if renverse else h * 0.4),
              (h * 0.24, h * 0.24, h), 'Mante/Cristaux', pitch=pente * math.cos(ang), roll=(180 if renverse else 0)
              + pente * math.sin(ang), mat=QUARTZ)


def lumiere(e, n, z, force, portee, couleur, dossier='Mante/Lumieres'):
    li = eas.spawn_actor_from_class(unreal.PointLight, U(e, n, z))
    c = li.point_light_component
    c.set_editor_property('intensity', force)
    c.set_editor_property('attenuation_radius', portee * 100.0)
    c.set_light_color(unreal.LinearColor(couleur[0], couleur[1], couleur[2], 1))
    c.set_editor_property('cast_shadows', False)
    li.set_folder_path(dossier)


FROID, CHAUD = (0.6, 0.75, 1.0), (1.0, 0.72, 0.42)
for i, (e, n, t) in enumerate(((0.5, 65, 4.5), (-1.5, 84, 6.0), (1, 99, 3.5), (20, 61.5, 3.0), (39, 65, 5.0),
                               (43, 84, 6.5), (39, 100, 4.0), (33, 102, 2.5), (9, 61.5, 2.5), (31, 61, 3.5))):
    aiguilles(e, n, SOL0 - 0.3, t, 100 + i)
    lumiere(e + (20 - e) * 0.12, n + (83 - n) * 0.12, SOL0 + t * 0.6, 2500.0, 11.0, FROID)
for i, (e, n, t) in enumerate(((12, 74, 4.0), (30, 92, 5.0), (8, 92, 3.0), (32, 72, 3.5), (21, 84, 6.0))):
    aiguilles(e, n, SOL0 + 16.0 - (0.0 if e == 21 else 1.5), t, 200 + i, renverse=True)
lumiere(21, 84, SOL0 + 11, 30000.0, 32.0, FROID)
# boyau : quelques cristaux au depart, puis la lumiere se rechauffe jusqu'au jour
longueurs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(BOYAU, BOYAU[1:])]
total, s = sum(longueurs), 8.0
while s < total - 2:
    reste = s
    for (a, b), ln in zip(zip(BOYAU, BOYAU[1:]), longueurs):
        if reste <= ln:
            break
        reste -= ln
    t = reste / ln
    e, n, z = [a[k] + (b[k] - a[k]) * t for k in range(3)]
    k = ns['doux']((s - 30) / (total - 50))
    if s < total - 22:                                     # les derniers metres sont eclaires par le jour
        lumiere(e, n, z + 4.8, 3500.0 - 1000.0 * k, 12.0,
                tuple(FROID[j] + (CHAUD[j] - FROID[j]) * k for j in range(3)))
    if s < 45:
        ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        cote = 1 if int(s / 13) % 2 else -1
        aiguilles(e - uy * 3.0 * cote, n + ux * 3.0 * cote, z - 0.2, 1.8 - s / 40.0, int(s))
    s += 13.0

# exposition fixe limitee a la caverne (le dehors garde la sienne)
for label, (e, n, z), (de, dn, dz) in (('Expo_Mante', (20, 83, -20), (27, 25, 10)),
                                       ('Expo_Boyau_Bas', (30, 124, -20), (24, 22, 12)),
                                       ('Expo_Boyau_Haut', (27, 156, -7), (27, 12, 10)),
                                       ('Expo_Boyau_Sortie', (22, 173, 6), (18, 10, 8))):
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, U(e, n, z))
    ppv.set_actor_scale3d(V(dn, de, dz))
    ppv.set_editor_property('unbound', False)
    ppv.set_editor_property('priority', 10.0)
    ppv.set_editor_property('blend_radius', 300.0)
    st = ppv.get_editor_property('settings')
    for k_, v in (('override_auto_exposure_min_brightness', True), ('auto_exposure_min_brightness', 8.2),
                  ('override_auto_exposure_max_brightness', True), ('auto_exposure_max_brightness', 8.2)):
        st.set_editor_property(k_, v)
    ppv.set_editor_property('settings', st)
    ppv.set_actor_label(label)
    ppv.set_folder_path('Mante/Ciel')
nv = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, U(28, 152, -9))
nv.set_actor_scale3d(V(58, 34, 26))
nv.set_folder_path('Mante/Nav')
nv.set_actor_label('NavBounds_Boyau')
les.save_current_level()

# ---------------------------------------------------------------- monde : ancienne arene en blocs
les.load_level(MONDE)
w = ues.get_editor_world()
otes = []
for a in list(eas.get_all_level_actors()):
    l = a.get_actor_label()
    if a.get_path_name().split(':')[0].split('.')[-1] == 'SL_C2a' and (
            l.startswith(('Arene_Sol', 'Arene_Mur_', 'Arene_Sortie_'))):
        otes.append(l)
        eas.destroy_actor(a)
if 'SL_C2a_Mante' not in [niv.get_outer().get_name() for niv in unreal.EditorLevelUtils.get_levels(w)]:
    assert unreal.EditorLevelUtils.add_level_to_world(w, MAP, unreal.LevelStreamingAlwaysLoaded)
les.set_current_level_by_name('L_Monde_Acte1')
les.save_all_dirty_levels()
RESULT['retires'] = otes
