"""Repose au sol tous les decors SM_Prop_* en surface de L_Monde_Acte1 ; retire ceux qui n'ont plus de sol dessous
ou qui depassent dans le vide. Les souterrains ne sont pas touches. Relancable."""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert W.get_name() == 'L_Monde_Acte1'


def nv(a):
    return a.get_path_name().split(':')[0].split('.')[-1]


props, murs, sans_col = [], [], []
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == 'Barrieres':
        murs.append(a)
        continue
    if a.get_class().get_name() != 'StaticMeshActor' or not a.static_mesh_component.static_mesh:
        continue
    nom = a.static_mesh_component.static_mesh.get_name()
    if nom.startswith('SM_Cont_'):
        if str(a.static_mesh_component.get_collision_profile_name()) == 'NoCollision':
            sans_col.append(a)
    elif nom.startswith(('SM_Prop_', 'SM_Palmier_')) and nv(a) not in ('SL_C2_Souterrain', 'SL_C2a_Mante'):
        if not a.get_actor_label().startswith('Sortie_Paroi'):     # encastres dans la paroi, pas poses au sol
            props.append(a)
for a in sans_col:                                                 # le temps des mesures
    a.static_mesh_component.set_collision_profile_name('BlockAll')


def sol(x, y, z0):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(W, unreal.Vector(x, y, z0), unreal.Vector(x, y, z0 - 12000),
                                                            'Pawn', False, murs + props,
                                                            unreal.DrawDebugTrace.NONE, True)
    return None if hit is None else hit.to_tuple()[4].z


bilan, a_retirer = {}, []
for a in props:
    nom = a.static_mesh_component.static_mesh.get_name()
    o, x = a.get_actor_bounds(False)
    l = a.get_actor_location()
    arbre = 'Arbre' in nom or 'Palmier' in nom or 'Panneau' in nom
    r = 60.0 if arbre else 0.5 * min(x.x, x.y)
    cx, cy = (l.x, l.y) if arbre else (o.x, o.y)
    bas, haut = o.z - x.z, 2 * x.z
    zs = [sol(cx + dx * r, cy + dy * r, bas + 600) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    b = bilan.setdefault(nv(a), [0, 0])
    if 'Palmes' in nom:
        continue
    if zs[0] is None:
        zs[0] = sol(cx, cy, bas + 6000)
        if zs[0] is None:
            a_retirer.append(a)
            b[1] += 1
            continue
    z = min(v for v in zs if v is not None)
    ecart = bas - z
    if ecart <= 10:
        continue
    if ecart > max(250.0, 0.8 * haut) and not arbre:               # en surplomb d'une falaise : on retire
        a_retirer.append(a)
        b[1] += 1
        continue
    a.set_actor_location(unreal.Vector(l.x, l.y, l.z - ecart - 0.05 * haut), False, False)
    b[0] += 1
    if 'Palmier_Tronc' in nom:                                     # les palmes suivent leur tronc
        for p in props:
            q = p.get_actor_location()
            if 'Palmes' in p.static_mesh_component.static_mesh.get_name() and abs(q.x - l.x) < 150 \
                    and abs(q.y - l.y) < 150:
                p.set_actor_location(unreal.Vector(q.x, q.y, q.z - ecart - 0.05 * haut), False, False)
for a in a_retirer:
    eas.destroy_actor(a)
for a in sans_col:
    a.static_mesh_component.set_collision_profile_name('NoCollision')
les.save_all_dirty_levels()
RESULT = {'reposes, retires': bilan, 'total': len(props)}
