"""MAP-Mines -- cherche les jours dans la mine du monde (L_Monde_Acte1 ouvert, hors PIE).

execute_python : exec(<ce fichier>, g) avec g = {'unreal': unreal} ; lire g['RESULT'].
Des points navigables de la mine, des rayons dans toutes les directions : un rayon qui ne touche rien,
ou qui touche autre chose que la mine / le village, est passe par un trou.
"""
import math
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
SL = unreal.SystemLibrary
NS = unreal.NavigationSystemV1
V = unreal.Vector
w = ues.get_editor_world()
DECAL = unreal.Transform(location=V(66100, 22600, 1000), rotation=unreal.Rotator(roll=0, pitch=0, yaw=-167.5))


def monde(p):
    return unreal.MathLibrary.transform_location(DECAL, p)


def local(p):
    return unreal.MathLibrary.inverse_transform_location(DECAL, p)


def pol(t, r, z):
    a = math.radians(t)
    return monde(V(r * math.cos(a), r * math.sin(a), z))


# seuls comptent les points accessibles a pied (pas le dessus de la roche) : spirale et antre
GRAINES = []
for t_, r_, z_ in ((7.5, 2200, 5800), (277, 2200, 4600), (547, 2200, 3400), (0, 950, 0)):
    q_ = NS.project_point_to_navigation(w, pol(t_, r_, z_), None, None, V(400, 400, 400))
    if q_ is not None:
        GRAINES.append(q_)


def accessible(p):
    for g_ in GRAINES:
        c = NS.find_path_to_location_synchronously(w, g_, p)
        if c is not None and c.is_valid() and not c.is_partial():
            return True
    return False


yeux, vus = [], set()
for i in range(-30, 31):
    for j in range(-30, 31):
        for z in range(150, 6600, 300):
            q = monde(V(i * 150.0, j * 150.0, z))
            p = NS.project_point_to_navigation(w, q, None, None, V(60, 60, 160))
            if p is None:
                continue
            k = (int(p.x // 250), int(p.y // 250), int(p.z // 200))
            if k not in vus:
                vus.add(k)
                if not accessible(p):
                    continue
                yeux.append(V(p.x, p.y, p.z + 160))

N = 1600
DIRS = []
for k in range(N):
    z = -0.85 + 1.8 * (k + 0.5) / N
    r, a = math.sqrt(max(0.0, 1 - z * z)), k * 2.399963
    DIRS.append(V(r * math.cos(a), r * math.sin(a), z))
VOISINS = [[m for m in range(N) if m != k and DIRS[k].dot(DIRS[m]) > 0.99] for k in range(N)]

niveaux = {}


def dehors(acteur):
    if acteur is None:
        return True
    n = acteur.get_path_name().split(':')[0].split('.')[-1]
    return n not in ('SL_C2_Puits', 'SL_C2_Souterrain')


trous, touches, envers, AVANT, DIRE = [], {}, [], [], []
for o in yeux:
    dist, fuit = [None] * N, []
    for k, d in enumerate(DIRS):
        h = SL.line_trace_single_by_profile(w, o, V(o.x + d.x * 20000, o.y + d.y * 20000, o.z + d.z * 20000),
                                            'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
        t = None if h is None else h.to_tuple()
        if t is None or dehors(t[9]):
            fuit.append(k)
            nom = 'RIEN' if t is None or t[9] is None else (t[9].get_path_name().split(':')[0].split('.')[-1] + '/' + t[9].get_actor_label())
            touches[nom] = touches.get(nom, 0) + 1
        else:
            dist[k] = t[3]
            if t[7].dot(d) > 0.2:
                envers.append((t[4], o, t[9]))
    AVANT.append((o, dist))
    for k in fuit:
        ds = sorted(dist[m] for m in VOISINS[k] if dist[m] is not None)
        if not ds:
            continue
        r, d = ds[len(ds) // 2], DIRS[k]
        trous.append((V(o.x + d.x * r, o.y + d.y * r, o.z + d.z * r), o))
        DIRE.append((trous[-1][0], o, d))

# regroupement des sorties proches
groupes = []
for p, o in trous:
    for g in groupes:
        if (p - g['p']).length() < 350:
            g['n'] += 1
            if (o - p).length() < (g['o'] - p).length():
                g['o'] = o
            break
    else:
        groupes.append({'p': p, 'o': o, 'n': 1})
groupes.sort(key=lambda g: -g['n'])


def info(g):
    lp, lo = local(g['p']), local(g['o'])
    return {'n': g['n'],
            'angle_r_z': (round(math.degrees(math.atan2(lp.y, lp.x))), int(math.hypot(lp.x, lp.y)), int(lp.z)),
            'oeil': (round(math.degrees(math.atan2(lo.y, lo.x))), int(math.hypot(lo.x, lo.y)), int(lo.z)),
            'monde': (int(g['p'].x), int(g['p'].y), int(g['p'].z))}


dos = []
for p_, o_, a_ in envers:
    for g_ in dos:
        if (p_ - g_['p']).length() < 350:
            g_['n'] += 1
            break
    else:
        dos.append({'p': p_, 'o': o_, 'n': 1, 'nom': a_.get_actor_label()})
dos.sort(key=lambda g_: -g_['n'])
RESULT = {'envers': len(envers), 'envers_liste': [dict(info(g_), nom=g_['nom']) for g_ in dos[:15]], 'graines': len(GRAINES), 'touches': sorted(touches.items(), key=lambda x: -x[1])[:15], 'yeux': len(yeux), 'rayons_sortis': len(trous), 'groupes': len(groupes),
          'liste': [info(g) for g in groupes[:40]]}
GROUPES, YEUX = groupes, yeux


def depasse(acteur, avant):
    """vrai si la plaque cache une surface qui etait visible avant sa pose (elle depasse dans le vide)."""
    c, ext = acteur.get_actor_bounds(False)
    rayon = ext.length()
    comp = acteur.static_mesh_component
    for o, dist in avant:
        v = c - o
        ecart = v.length()
        if ecart > 3000:
            continue
        cosmax = -1.0 if ecart <= rayon else math.cos(math.asin(rayon / ecart))
        u = v * (1.0 / max(1.0, ecart))
        for k, d in enumerate(DIRS):
            if dist[k] is None or d.dot(u) < cosmax:
                continue
            h = comp.line_trace_component(o, V(o.x + d.x * dist[k], o.y + d.y * dist[k], o.z + d.z * dist[k]),
                                          False, False, False)
            if h is None or (isinstance(h, tuple) and not h[0]):
                continue
            point = h[0] if not isinstance(h, tuple) else [x for x in h if isinstance(x, unreal.Vector)][0]
            if (point - o).length() < dist[k] - 40:
                return True
    return False


def localiser():
    """remplace la position estimee de chaque jour par le bord reel de l'ouverture (rayons voisins)."""
    for gr in GROUPES:
        d = [x[2] for x in DIRE if (x[1] - gr['o']).length() < 1 and (x[0] - gr['p']).length() < 400]
        if not d:
            continue
        d, o = d[0], gr['o']
        a = d.cross(V(0, 0, 1))
        a = a * (1.0 / max(a.length(), 1e-3))
        b = d.cross(a)
        for ang in (0.3, 0.7, 1.5, 3.0, 6.0):
            t = math.tan(math.radians(ang))
            bords = []
            for k in range(8):
                e = d + (a * math.cos(k * 0.785) + b * math.sin(k * 0.785)) * t
                e = e * (1.0 / e.length())
                h = SL.line_trace_single_by_profile(w, o, o + e * 20000, 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True)
                if h is not None and not dehors(h.to_tuple()[9]):
                    bords.append(h.to_tuple()[3])
            if bords:
                gr['p'] = o + d * min(bords)
                break


def boucher(avant):
    """une plaque de roche derriere chaque jour, seulement si elle ne depasse pas (dans SL_C2_Puits)."""
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    assert les.set_current_level_by_name('SL_C2_Puits')
    roche = None
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('SM_Puits_Haut'):
            roche = a.static_mesh_component.get_material(0)
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    poses = 0
    for g in GROUPES:
        d = g['p'] - g['o']
        d = d * (1.0 / max(1.0, d.length()))
        for taille, recul in ((3.0, 90), (3.0, 220), (2.0, 60), (2.0, 160), (2.0, 320), (1.2, 50), (1.2, 140), (0.7, 40), (0.7, 120), (4.5, 300), (4.5, 600)):
            a = eas.spawn_actor_from_object(cube, g['p'] + d * float(recul), unreal.MathLibrary.make_rot_from_x(d))
            a.set_actor_scale3d(V(0.6, taille, taille))
            if depasse(a, avant):
                eas.destroy_actor(a)
                continue
            a.static_mesh_component.set_material(0, roche)
            a.set_actor_label('Bouche_Trou')
            a.set_folder_path('Puits/Bouche_Trous')
            poses += 1
            break
    return poses


def arrete(comp, o, d):
    h = comp.line_trace_component(o, V(o.x + d.x * 20000, o.y + d.y * 20000, o.z + d.z * 20000), False, False, False)
    return not (h is None or (isinstance(h, tuple) and not h[0]))


def finir(avant):
    """fentes rebelles : plaque essayee a plusieurs profondeurs, formes et orientations,
    gardee si elle arrete tous les rayons du jour sans depasser dans le vide."""
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    assert les.set_current_level_by_name('SL_C2_Puits')
    roche = None
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('SM_Puits_Haut'):
            roche = a.static_mesh_component.get_material(0)
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    bilan, poses = [], []
    for p_, o0, d0 in DIRE:
        if not any((p_ - g['p']).length() < 450 for g in GROUPES) or any(arrete(c_, o0, d0) for c_ in poses):
            continue
        essai = eas.spawn_actor_from_object(cube, V(0, 0, -100000))
        comp = essai.static_mesh_component
        trouve = False
        base = (p_ - o0).length()
        for recul in (10, 40, 80, 130, 200, 300, 450, 700, 1000, 1500, 2200, -30, -80):
            centre = o0 + d0 * max(30.0, base + recul)
            for cote in (0.25, 0.6, 1.2, 2.5, 5.0):
                for r in ('face', 'plat', 'mur'):
                    if r == 'face':
                        rot, ech = unreal.MathLibrary.make_rot_from_x(d0), V(0.15, cote, cote)
                    elif r == 'plat':
                        rot, ech = unreal.Rotator(roll=0, pitch=0, yaw=0), V(cote, cote, 0.15)
                    else:
                        rot = unreal.MathLibrary.make_rot_from_x(V(centre.x - 66100, centre.y - 22600, 0))
                        ech = V(0.15, cote, cote)
                    essai.set_actor_location_and_rotation(centre, rot, False, True)
                    essai.set_actor_scale3d(ech)
                    if arrete(comp, o0, d0) and not depasse(essai, avant):
                        trouve = True
                        break
                if trouve:
                    break
            if trouve:
                break
        if trouve:
            comp.set_material(0, roche)
            essai.set_actor_label('Bouche_Trou')
            essai.set_folder_path('Puits/Bouche_Trous')
            poses.append(comp)
        else:
            eas.destroy_actor(essai)
        bilan.append(trouve)
    return [sum(bilan), len(bilan) - sum(bilan)]
