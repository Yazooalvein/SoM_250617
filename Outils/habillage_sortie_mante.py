"""Habillage de la sortie du boyau (apres sortie_mante.py), dans L_Monde_Acte1 : blocs a demi enterres autour de la
bouche, vegetation sur la butte, decors reposes au sol, murs invisibles au pied de la butte cote C2b. Relancable."""
import math
import random
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert W.get_name() == 'L_Monde_Acte1'
V = unreal.Vector


def nv(a):
    return a.get_path_name().split(':')[0].split('.')[-1]


dalles, props, murs = [], [], []
for a in list(eas.get_all_level_actors()):
    f = str(a.get_folder_path())
    if f == 'Mante/Rochers':
        eas.destroy_actor(a)
    elif f == 'Barrieres':
        murs.append(a)
    elif a.get_class().get_name() == 'StaticMeshActor' and a.static_mesh_component.static_mesh:
        if a.static_mesh_component.static_mesh.get_name().startswith('SM_Prop_') and nv(a) in ('SL_C2a', 'SL_C2b',
                                                                                              'SL_Terrain'):
            props.append(a)


def sol(e, n):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(W, V(n * 100, e * 100, 6000), V(n * 100, e * 100, -800),
                                                            'Pawn', False, murs + props,
                                                            unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else hit.to_tuple()[4].z / 100.0


def pente(e, n):
    v = [sol(e + 1, n), sol(e - 1, n), sol(e, n + 1), sol(e, n - 1)]
    return 9.0 if None in v else math.hypot(v[0] - v[1], v[2] - v[3]) / 2.0


def asseoir(a, k):
    """pose le bas de l'acteur sur le point le plus bas de son appui, enfonce de k x hauteur."""
    o, x = a.get_actor_bounds(False)
    r = 0.6 if 'Arbre' in a.static_mesh_component.static_mesh.get_name() else 0.5 * min(x.x, x.y) / 100.0
    e, n = o.y / 100.0, o.x / 100.0
    zs = [sol(e + dx * r, n + dy * r) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    if zs[0] is None:
        return False
    z = min(v for v in zs if v is not None) * 100.0 - k * 2 * x.z
    l = a.get_actor_location()
    a.set_actor_location(V(l.x, l.y, l.z + z - (o.z - x.z)), False, False)
    return True


# decors existants de la zone : hors du seuil, reposes
otes = poses = 0
for a in list(props):
    o, x = a.get_actor_bounds(False)
    e, n = o.y / 100.0, o.x / 100.0
    if not (-12 <= e <= 68 and 144 <= n <= 201):
        continue
    if (23 <= e <= 37 and 182 <= n <= 198) or a.get_actor_label().startswith('Sortie_'):
        props.remove(a)
        eas.destroy_actor(a)
        otes += 1
    elif asseoir(a, 0.04):
        poses += 1

# blocs et vegetation
rnd = random.Random(271)
def MESH(nom):
    dossier = 'Props' if nom.startswith(('Roche', 'Amas')) else 'Vegetation'
    return unreal.load_asset('/Game/Art/_V2/%s/SM_Prop_%s_V2' % (dossier, nom))


def planter(nom, e, n, h, enfoui, collide=True):
    m = MESH(nom)
    bb = m.get_bounding_box()
    k = h * 100.0 / (bb.max.z - bb.min.z)
    a = eas.spawn_actor_from_object(m, V(n * 100, e * 100, 3000), unreal.Rotator(roll=0, pitch=0,
                                                                                  yaw=rnd.uniform(0, 360)))
    a.set_actor_scale3d(V(k, k, k))
    a.set_actor_label('Sortie_%s_%d_%d' % (nom, e, n))
    a.set_folder_path('Habillage/Props')
    if not collide:
        a.static_mesh_component.set_collision_profile_name('NoCollision')
    props.append(a)                                            # sinon le rayon de pose touche l'acteur lui-meme
    if not asseoir(a, enfoui):
        props.remove(a)
        eas.destroy_actor(a)


les.set_current_level_by_name('SL_C2b')
for nom, e, n, h in (('RocheGrosse', 24.6, 184.6, 5.2), ('RocheGrosse', 35.8, 184.2, 4.2),
                     ('RocheMoyenne', 23.0, 187.5, 2.2), ('RocheMoyenne', 37.6, 187.4, 2.6),
                     ('AmasPierres', 25.4, 188.4, 1.0), ('RocheGrosse', 19.0, 186.5, 3.4),
                     ('RocheMoyenne', 41.5, 186.0, 2.0), ('AmasPierres', 36.0, 190.0, 0.9),
                     ('RocheMoyenne', 27.0, 181.0, 2.4), ('RocheMoyenne', 33.5, 180.0, 1.8),
                     ('RocheGrosse', 14.0, 178.0, 3.0), ('RocheGrosse', 46.0, 176.0, 3.4)):
    planter(nom, e, n, h, 0.35)


def encastrer(nom, e, z, h):
    """rocher a moitie pris dans la paroi : centre sur la surface touchee depuis le nord."""
    hit = unreal.SystemLibrary.line_trace_single_by_profile(W, V(20000, e * 100, z * 100), V(17500, e * 100, z * 100),
                                                            'Pawn', False, murs + props,
                                                            unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return
    p = hit.to_tuple()[4]
    m = MESH(nom)
    bb = m.get_bounding_box()
    k = h * 100.0 / (bb.max.z - bb.min.z)
    a = eas.spawn_actor_from_object(m, p, unreal.Rotator(roll=rnd.uniform(-14, 14), pitch=rnd.uniform(-14, 14),
                                                         yaw=rnd.uniform(0, 360)))
    a.set_actor_scale3d(V(k, k, k))
    o, _ = a.get_actor_bounds(False)
    l = a.get_actor_location()
    a.set_actor_location(V(l.x + p.x - o.x - h * 30, l.y + p.y - o.y, l.z + p.z - o.z), False, False)
    a.set_actor_label('Sortie_Paroi_%s_%d_%d' % (nom, e * 10, z * 10))
    a.set_folder_path('Habillage/Props')
    props.append(a)


for e, z, h in ((24.6, 7.0, 4.4), (24.8, 9.6, 3.8), (26.2, 11.8, 3.4), (28.6, 13.0, 3.0), (31.2, 13.1, 3.2),
                (33.8, 11.9, 3.4), (35.2, 9.6, 3.8), (35.4, 7.0, 4.4), (21.2, 7.5, 4.6), (22.0, 11.0, 4.0),
                (38.8, 7.5, 4.6), (38.0, 11.0, 4.0), (18.0, 8.0, 3.6), (42.0, 8.0, 3.6)):
    encastrer('RocheGrosse' if h >= 2.8 else 'RocheMoyenne', e, z, h)
for noms, nb, h0, h1, ecart, pmax in ((('ArbreVivantA', 'ArbreVivantB'), 18, 5.0, 8.5, 5.0, 0.6),
                                      (('BuissonA', 'BuissonB'), 40, 0.9, 1.6, 2.2, 1.0),
                                      (('Fougere', 'HerbeHaute'), 90, 0.5, 1.0, 1.2, 1.1)):
    pris, essais = [], 0
    while len(pris) < nb and essais < 4000:
        essais += 1
        e, n = rnd.uniform(2, 58), rnd.uniform(154, 189)
        if (21 <= e <= 39 and n > 179) or any(math.hypot(e - a, n - b) < ecart for a, b in pris):
            continue
        if pente(e, n) > pmax:
            continue
        pris.append((e, n))
        planter(rnd.choice(noms), e, n, rnd.uniform(h0, h1), 0.08, collide=False)

# murs invisibles au pied de la butte, ouverts devant la bouche
modele = next(a for a in murs if nv(a) == 'SL_C2b')
for a in list(murs):
    if a.get_actor_label().startswith('Mur_Sortie'):
        murs.remove(a)
        eas.destroy_actor(a)
TRACE = ([(9, 191), (15, 189), (20, 187), (24, 186), (26.6, 184.2)], [(33.4, 184.2), (36, 186), (40, 187), (45, 187)])
i = 0
for ligne in TRACE:
    for a_, b_ in zip(ligne, ligne[1:]):
        de, dn = b_[0] - a_[0], b_[1] - a_[1]
        ln = math.hypot(de, dn)
        m = eas.duplicate_actor(modele)
        m.set_actor_location_and_rotation(V((a_[1] + b_[1]) * 50, (a_[0] + b_[0]) * 50, 1100),
                                          unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(math.atan2(de, dn))),
                                          False, False)
        m.set_actor_scale3d(V(ln + 0.6, 0.6, 12))
        m.set_actor_label('Mur_Sortie_%02d' % i)
        m.set_folder_path('Barrieres')
        i += 1
les.set_current_level_by_name('L_Monde_Acte1')
les.save_all_dirty_levels()
RESULT = {'retires': otes, 'reposes': poses, 'murs': i}
