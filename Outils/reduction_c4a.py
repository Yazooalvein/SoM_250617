"""MAP-Acte1 (27/12/2026) -- C4a reduit a la halte et au belvedere : reprise PARTIELLE du monde, au nord de n = 1024.

Suppose continent.py deja mis a jour et /Game/Maps/Test/L_C4aB_Organique creee (organique_c4.py, CARTE 'C4aB').
Ne touche ni a C2, ni aux souterrains, ni a la sortie de montagne, ni a C3. A lancer UNE fois.
Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read(), {'unreal': unreal})
"""
import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
S = open(PROJ + 'Outils/continent.py', encoding='utf-8').read()


def bloc_(debut, fin):
    i = S.index(debut)
    return S[i:S.index(fin, i)]


DN = -314.0                        # decalage vers le sud de tout ce qui suit C4a
J_MIN = 8                          # premiere rangee de dalles refaite (n >= 1024)
les_ = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les_.load_level('/Game/Maps/Test/L_Souterrains_Organique')          # aucun sous-niveau du monde charge
ns = {'unreal': unreal}
exec(S[S.index('import heapq'):S.index('assert not les.is_in_play_in_editor()')], ns)
exec(bloc_('OFF = {', 'mat = materiau()'), ns)
math, I0, J0, TS = ns['math'], ns['I0'], ns['J0'], ns['TS']
les, eas, EAL, ues = ns['les'], ns['eas'], ns['EAL'], ns['ues']

# ---------------------------------------------------------------- raccord avec la rangee conservee
MQ, LST = unreal.GeometryScript_MeshQueries, unreal.GeometryScript_List
bord = {}
for i in range(ns['I0'], ns['I1']):
    p = '/Game/Art/Horizon/SM_Cont_%d_%d' % (i - I0, J_MIN - 1 - J0)
    if not EAL.does_asset_exist(p):
        continue
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        unreal.load_asset(p), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    res = MQ.get_all_vertex_positions(dm, False)
    lst = [r for r in res if isinstance(r, unreal.GeometryScriptVectorList)][0]
    for v in LST.convert_vector_list_to_array(lst):
        if abs(v.x - J_MIN * TS * 100) < 1:
            e = round(v.y / 100.0)
            bord[e] = max(bord.get(e, -1e9), v.z / 100.0)           # pas la jupe
cles = sorted(bord)


def ancien(e):
    import bisect
    k = bisect.bisect_left(cles, e)
    if k < len(cles) and cles[k] == e:
        return bord[e]
    if k == 0 or k == len(cles):
        return None
    a, b = cles[k - 1], cles[k]
    return bord[a] + (bord[b] - bord[a]) * (e - a) / (b - a)


H0 = ns['H']
N_BORD = float(J_MIN * TS)


def H(e, n):
    h, d = H0(e, n)
    if n < N_BORD + 48:
        z = ancien(e)
        if z is not None:
            h += (z - ns['monde'](e, N_BORD)[0]) * (1 - ns['smooth']((n - N_BORD) / 48.0))
    return h, d


ns['H'] = H
ns['PAS_TOUT'] = dict(ns['PAS'])
boucle = bloc_('mat = materiau()', '# ---------------------------------------------------------------- sous-niveaux')
boucle = boucle.replace('for (i, j), s in sorted(PAS.items()):',
                        'for (i, j), s in sorted(kv for kv in PAS.items() if kv[0][1] >= %d):' % J_MIN)
exec(boucle, ns)
TUILES = ns['TUILES']

# ---------------------------------------------------------------- sous-niveau C4a, puis C4b et C5 decales
# nouveau nom : save_map refuse d'ecraser l'ancien SL_C4a
niv = bloc_('# ---------------------------------------------------------------- sous-niveaux', 'for nom, src in SOURCES.items():')
a_remplacer = "dst = '%s/SL_%s' % (DIR, nom)"
assert a_remplacer in niv
exec(niv.replace(a_remplacer, "dst = '%s/SL_%s' % (DIR, {'C4a': 'C4a_Belvedere'}.get(nom, nom))"), ns)
ns['sous_niveau']('C4a', ns['SOURCES']['C4a'])
DIR = ns['DIR']
for nom in ('C4b', 'C5'):
    les.load_level('%s/SL_%s' % (DIR, nom))
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() not in ('WorldSettings', 'Brush') and not a.get_attach_parent_actor():
            a.add_actor_world_offset(unreal.Vector(DN * 100, 0, 0), False, False)
    les.save_current_level()

# ---------------------------------------------------------------- terrain : dalles, barrieres et navigation des vallees
les.load_level(DIR + '/SL_Terrain')
voulues = {c.split('.')[0].split('/')[-1]: (c, s) for c, s in TUILES}
posees, retirees, decales = set(), [], 0
for a in list(eas.get_all_level_actors()):
    sm = a.static_mesh_component.static_mesh if isinstance(a, unreal.StaticMeshActor) else None
    nom = sm.get_name() if sm else ''
    if nom.startswith('SM_Cont_'):
        if int(nom.split('_')[-1]) + J0 >= J_MIN:
            if nom in voulues:
                posees.add(nom)
            else:
                retirees.append(nom)
                eas.destroy_actor(a)
    elif a.get_actor_location().x / 100.0 > 1450:                    # L3_Vallee et L4_Port
        a.add_actor_world_offset(unreal.Vector(DN * 100, 0, 0), False, False)
        decales += 1
for nom, (chemin, s) in voulues.items():
    if nom in posees:                                               # dalle gardee : son pas a pu changer
        for a in eas.get_all_level_actors():
            if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh \
                    and a.static_mesh_component.static_mesh.get_name() == nom:
                c = a.static_mesh_component
                c.set_collision_profile_name('BlockAll' if s < 8 else 'NoCollision')
                c.set_editor_property('can_ever_affect_navigation', s < 8)
        continue
    a = eas.spawn_actor_from_object(unreal.load_asset(chemin), unreal.Vector(0, 0, 0))
    a.set_folder_path('Terrain')
    a.set_actor_label(nom)
    if s < 8:
        c = a.static_mesh_component
        c.set_collision_profile_name('BlockAll')
        c.set_editor_property('can_ever_affect_navigation', True)
les.save_current_level()

# ---------------------------------------------------------------- monde : mer, props, navigation
les.load_level(ns['MONDE'])
for a in list(eas.get_all_level_actors()):
    l = a.get_actor_label()
    if l.startswith('Mer_') and a.get_actor_location().x / 100.0 > 960:
        eas.destroy_actor(a)
les.set_current_level_by_name('L_Monde_Acte1')
w = ues.get_editor_world()
for niveau in unreal.EditorLevelUtils.get_levels(w):
    if niveau.get_outer().get_name() == 'SL_C4a':
        assert unreal.EditorLevelUtils.remove_level_from_world(niveau)
assert unreal.EditorLevelUtils.add_level_to_world(w, DIR + '/SL_C4a_Belvedere', unreal.LevelStreamingAlwaysLoaded)
les.set_current_level_by_name('L_Monde_Acte1')
ns['mer'] = unreal.load_asset('/Game/Maps/Test/GB_Materials/MI_GB_Mer')
mer = bloc_('for n0_ in range(-640, 2440, 80):', 'def decor(mesh,')
exec(mer.replace('range(-640, 2440, 80)', 'range(960, 2440, 80)'), ns)
les.save_all_dirty_levels()
RESULT = {'tuiles': len(TUILES), 'retirees': retirees, 'actors_vallees': decales,
          'ecart_raccord_max': round(max(abs(bord[e] - ns['monde'](e, N_BORD)[0]) for e in cles), 1),
          'murs_ouverts': ns['RESULT']['murs_ouverts'], 'props_c4a': ns['RESULT']['props']}
