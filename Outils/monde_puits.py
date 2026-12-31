"""MAP-Mines -- le puits devore dans le monde (L_Monde_Acte1), a la place des anciennes mines.

Editeur, hors PIE, rien de non sauvegarde : execute_python avec  exec(open(<ce fichier>).read(), {'unreal': unreal})
1. SL_C2_Puits = copie de L_Puits_Organique (assets copies dans Monde_Acte1/Puits), identifiants C2, sans ciel.
2. SL_C2_Souterrain : anciennes mines retirees (acteurs + triangles de roche), rotonde de raccord a la descente.
3. SL_C2_Puits ajoute au monde, tourne et deplace (transformation de niveau).
Relancable seulement depuis un SL_C2_Souterrain d'origine (git).
"""
import math
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAL = unreal.EditorAssetLibrary
V = unreal.Vector
P = unreal.GeometryScript_Primitives
MQ = unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits
LST = unreal.GeometryScript_List
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SOUT = open(PROJ + 'Outils/organique_souterrain.py', encoding='utf-8').read()
exec(SOUT[SOUT.index('def bruit('):SOUT.index('def seg(')])
exec(SOUT[SOUT.index('def positions('):SOUT.index('def volume(')])

SRC, SL = '/Game/Maps/Test/L_Puits_Organique', '/Game/Maps/Monde_Acte1/SL_C2_Puits'
DIR = '/Game/Maps/Monde_Acte1/Puits'
MONDE = '/Game/Maps/L_Monde_Acte1'
# centre du puits : e 226, n 661, z 10 m ; la galerie d'entree (angle local 7.5) pointe vers la descente du village
CENTRE_N, CENTRE_E, HAUT, YAW = 661.0, 226.0, 10.0, -167.5
DECAL = unreal.Transform(location=V(CENTRE_N * 100, CENTRE_E * 100, HAUT * 100),
                         rotation=unreal.Rotator(roll=0, pitch=0, yaw=YAW))


def monde(p):
    return unreal.MathLibrary.transform_location(DECAL, p)


def angle(a):
    return (a + 180.0) % 360.0 - 180.0


assert not les.is_in_play_in_editor()
assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'carte non sauvegardee'

# ---------------------------------------------------------------- 1. sous-niveau du puits
# les trous du Jewel tournent avec la carte : Angles doit etre editable sur l'instance
_bp = EAL.load_asset('/Game/Characters/Enemies/Boss/BP_Boss_Jewel')
unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(_bp, 'Angles', True)
unreal.BlueprintEditorLibrary.compile_blueprint(_bp)
EAL.save_asset('/Game/Characters/Enemies/Boss/BP_Boss_Jewel')
if not EAL.does_asset_exist(SL):
    assert EAL.duplicate_asset(SRC, SL)
    assert EAL.save_asset(SL, only_if_is_dirty=False)
assert les.load_level(SL)
if not EAL.does_directory_exist(DIR):
    EAL.make_directory(DIR)
copies = {}


def copie(asset):
    """les assets de la carte de test sont recopies : organique_puits.py les detruit quand on le relance."""
    if asset is None or not asset.get_path_name().startswith('/Game/Maps/Test/Puits/'):
        return asset
    nom = asset.get_name()
    if nom not in copies:
        dest = DIR + '/' + nom
        if not EAL.does_asset_exist(dest):
            EAL.duplicate_asset(asset.get_path_name().split('.')[0], dest)
        copies[nom] = unreal.load_asset(dest)
        EAL.save_loaded_asset(copies[nom])
    return copies[nom]


CAP = (math.cos(math.radians(7.5)), math.sin(math.radians(7.5)))


def ouvrir_entree(a):
    """retire le bouchon du fond de la galerie d'entree (au-dessus du sol)."""
    sm = a.static_mesh_component.static_mesh
    m = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        sm, m, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    pts = positions(m)
    res = MQ.get_all_triangle_indices(m, False)
    tris = LST.convert_triangle_list_to_array([r for r in res if isinstance(r, unreal.GeometryScriptTriangleList)][0])
    retirer = []
    for i, t in enumerate(tris):
        x, y, z = [(getattr(pts[t.x], c) + getattr(pts[t.y], c) + getattr(pts[t.z], c)) / 3 for c in 'xyz']
        u, v = x * CAP[0] + y * CAP[1], -x * CAP[1] + y * CAP[0]
        if u > 4080 and abs(v) < 290 and 5815 < z < 6480:
            retirer.append(i)
    if not retirer:
        return 0
    _, sel = unreal.GeometryScript_MeshSelection.convert_index_array_to_mesh_selection(
        m, retirer, unreal.GeometryScriptMeshSelectionType.TRIANGLES)
    ME.delete_selected_triangles_from_mesh(m, sel)
    ecrire_mesh(m, sm)
    return len(retirer)


def ecrire_mesh(m, sm):
    o = unreal.GeometryScriptCopyMeshToAssetOptions()
    o.set_editor_property('enable_recompute_normals', False)
    o.set_editor_property('replace_materials', False)
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(m, sm, o, unreal.GeometryScriptMeshWriteLOD())
    EAL.save_loaded_asset(sm)


bouchon, renommes = 0, []
for a in list(eas.get_all_level_actors()):
    nom = a.get_class().get_name()
    if nom in ('DirectionalLight', 'SkyLight', 'SkyAtmosphere', 'ExponentialHeightFog', 'PlayerStart',
               'PostProcessVolume'):
        eas.destroy_actor(a)
        continue
    if nom == 'StaticMeshActor':
        c = a.static_mesh_component
        mats = [copie(c.get_material(i)) for i in range(c.get_num_materials())]
        sm = copie(c.static_mesh)
        if sm != c.static_mesh:
            c.set_static_mesh(sm)
        for i, m_ in enumerate(mats):
            c.set_material(i, m_)
        if a.get_actor_label().startswith('SM_Puits_Haut'):
            bouchon += ouvrir_entree(a)
    elif nom.startswith('BP_JewelPassage'):
        for k in ('BeteDepart', 'BeteArrivee'):
            a.set_editor_property(k, monde(a.get_editor_property(k)))
        imp = a.get_editor_property('Impulsion')
        a.set_editor_property('Impulsion', unreal.MathLibrary.rotate_angle_axis(imp, YAW, V(0, 0, 1)))
        sid = str(a.get_editor_property('ShortcutID')).replace('Passage_Puits', 'Passage_C2_Puits')
        a.set_editor_property('ShortcutID', sid)
        renommes.append(sid)
    elif nom.startswith('BP_Shortcut_'):
        sid = str(a.get_editor_property('ShortcutID')).replace('Shortcut_Puits', 'Shortcut_C2_Puits')
        a.set_editor_property('ShortcutID', sid)
        renommes.append(sid)
    elif nom.startswith('BP_Boss_Jewel'):
        a.set_editor_property('Angles', [angle(x + YAW) for x in a.get_editor_property('Angles')])
    elif nom.startswith('BP_Fountain_Actor'):
        a.set_actor_label('F_Jewel')
        for c in a.get_components_by_class(unreal.ActorComponent):
            if 'FountainComponent' in c.get_class().get_name():
                c.set_editor_property('FountainID', 'Fountain_C2_Jewel')
assert bouchon, 'bouchon de l entree introuvable'
ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 3300))
ppv.set_actor_scale3d(V(45, 45, 37))
ppv.set_editor_property('unbound', False)
ppv.set_editor_property('priority', 10.0)
ppv.set_editor_property('blend_radius', 300.0)
s = ppv.get_editor_property('settings')
for k, v in (('override_auto_exposure_min_brightness', True), ('auto_exposure_min_brightness', 8.2),
             ('override_auto_exposure_max_brightness', True), ('auto_exposure_max_brightness', 8.2)):
    s.set_editor_property(k, v)
ppv.set_editor_property('settings', s)
ppv.set_actor_label('Expo_Puits')
les.save_current_level()

# ---------------------------------------------------------------- 2. anciennes mines retirees
assert les.load_level(MONDE)
assert les.set_current_level_by_name('SL_C2_Souterrain')


def niveau(a):
    return a.get_path_name().split(':')[0].split('.')[-1]


def mine(x, y):
    """point (cm) appartenant aux anciennes mines."""
    n, e = x / 100.0, y / 100.0
    return n > 665 or e > 212 or (e > 200 and n > 636)


retires, tailles = 0, 0
for a in list(eas.get_all_level_actors()):
    if niveau(a) != 'SL_C2_Souterrain':
        continue
    d, label = str(a.get_folder_path()), a.get_actor_label()
    if label.startswith('Grotte_'):
        sm = a.static_mesh_component.static_mesh
        m = unreal.DynamicMesh()
        unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
            sm, m, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        pts = positions(m)
        res = MQ.get_all_triangle_indices(m, False)
        tris = LST.convert_triangle_list_to_array(
            [r for r in res if isinstance(r, unreal.GeometryScriptTriangleList)][0])
        dehors = [i for i, t in enumerate(tris)
                  if mine((pts[t.x].x + pts[t.y].x + pts[t.z].x) / 3, (pts[t.x].y + pts[t.y].y + pts[t.z].y) / 3)]
        if not dehors:
            continue
        if len(dehors) >= len(tris):
            eas.destroy_actor(a)
            retires += 1
            continue
        _, sel = unreal.GeometryScript_MeshSelection.convert_index_array_to_mesh_selection(
            m, dehors, unreal.GeometryScriptMeshSelectionType.TRIANGLES)
        ME.delete_selected_triangles_from_mesh(m, sel)
        ecrire_mesh(m, sm)
        tailles += 1
        continue
    loc = a.get_actor_location()
    if (d.split('/')[0] in ('Mines', 'Jewel') or label in ('Expo_Mines', 'Expo_Antre')
            or (d == 'Gameplay/Raccourcis' and label.startswith('Mines_'))
            or (a.get_class().get_name() != 'NavMeshBoundsVolume' and not label.startswith('Expo_')
                and mine(loc.x, loc.y))):
        eas.destroy_actor(a)
        retires += 1
    elif label == 'Sortie_Ouest_Porte':
        a.set_editor_property('RequiredBossID', 'Boss_Jewel')

# rotonde de raccord : la descente arrive par l'ouest, la galerie du puits part vers le nord
JN, JE, JZ = 621.5, 211.6, 68.0
ouvertures = [math.degrees(math.atan2(196.0 - JE, 622.5 - JN)), math.degrees(math.atan2(CENTRE_E - JE, CENTRE_N - JN))]


def boite(total, couleurs, cx, cy, cz, lx, ly, lz, yaw, sol=False):
    """boite (cm) subdivisee, bosselee comme le puits, sol plat."""
    m = unreal.DynamicMesh()
    pas = [max(1, int(math.ceil(v / 90.0))) for v in (lx, ly, lz)]
    P.append_box(m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 100.0, 100.0, 100.0, *pas)
    t = unreal.Transform(location=V(cx, cy, cz), rotation=unreal.Rotator(roll=0, pitch=0, yaw=yaw),
                         scale=V(lx / 100.0, ly / 100.0, lz / 100.0))
    pts = []
    for p in positions(m):
        q = unreal.MathLibrary.transform_location(t, V(p.x, p.y, p.z - 50.0))
        k = doux((q.z - JZ * 100 - 70.0) / 180.0)

        def b(ech, dec, q=q):
            return (bruit((q.x + q.z * 0.7) / ech + dec, (q.y - q.z * 0.5) / ech + dec * 1.7) - 0.5) * 2
        pts.append(V(q.x + k * 80 * b(420.0, 3.0), q.y + k * 80 * b(420.0, 17.0), q.z + k * 60 * b(380.0, 41.0)))
        c = 0.0 if sol and p.z > 99 else 1.0
        couleurs.append(unreal.LinearColor(c, c, c, 1))
    ME.set_all_mesh_vertex_positions(m, LST.convert_array_to_vector_list(pts))
    ME.append_mesh(total, m, unreal.Transform())


total, couleurs = unreal.DynamicMesh(), []
boite(total, couleurs, JN * 100, JE * 100, JZ * 100 - 50, 1900, 1900, 100, 0, True)
boite(total, couleurs, JN * 100, JE * 100, (JZ + 8.6) * 100, 1900, 1900, 100, 0)
for k in range(24):
    a = -180 + 15 * k
    if any(abs(angle(a - o)) < 36 for o in ouvertures):
        continue
    r = math.radians(a)
    boite(total, couleurs, JN * 100 + 850 * math.cos(r), JE * 100 + 850 * math.sin(r), (JZ + 4.0) * 100,
          150, 250, 1000, a)
unreal.GeometryScript_VertexColors.set_mesh_per_vertex_colors(total, LST.convert_array_to_color_list(couleurs))
opt = unreal.GeometryScriptSplitNormalsOptions()
opt.set_editor_property('opening_angle_deg', 50.0)
unreal.GeometryScript_Normals.compute_split_normals(total, opt, unreal.GeometryScriptCalculateNormalsOptions())
o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
o.set_editor_property('enable_nanite', False)
o.set_editor_property('enable_collision', True)
o.set_editor_property('collision_mode', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(total, DIR + '/SM_Puits_Rotonde', o)
rot_sm = unreal.load_asset(DIR + '/SM_Puits_Rotonde')
EAL.save_loaded_asset(rot_sm)
a = eas.spawn_actor_from_object(rot_sm, V(0, 0, 0))
a.static_mesh_component.set_material(0, unreal.load_asset('/Game/Maps/Monde_Acte1/Souterrains/MI_Cave_Village'))
a.set_actor_label('Rotonde_Puits')
a.set_folder_path('Village/Roche')
# encadrement des deux ouvertures (sinon jours sur les cotes et au-dessus des galeries)
def pierre(label, ang, z, ex, ey, ez):
    r = math.radians(ang)
    act = eas.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Cube'),
                                      V(JN * 100 + 850 * math.cos(r), JE * 100 + 850 * math.sin(r), z * 100),
                                      unreal.Rotator(roll=0, pitch=0, yaw=ang))
    act.set_actor_scale3d(V(ex, ey, ez))
    act.static_mesh_component.set_material(0, unreal.load_asset('/Game/Maps/Monde_Acte1/Souterrains/MI_Cave_Village'))
    act.set_actor_label(label)
    act.set_folder_path('Village/Roche')


o_village, o_puits = ouvertures
for cote in (-1, 1):
    pierre('Rotonde_Piedroit_Puits', o_puits + cote * 29, JZ + 4.0, 2.5, 3.0, 10.0)
    pierre('Rotonde_Piedroit_Village', o_village + cote * 36, JZ + 4.0, 2.5, 2.0, 10.0)
pierre('Rotonde_Linteau_Puits', o_puits, JZ + 9.4, 2.5, 11.0, 5.0)
pierre('Rotonde_Linteau_Village', o_village, JZ + 10.5, 2.5, 11.0, 5.0)
for ang in (-30, 150):
    li = eas.spawn_actor_from_class(unreal.PointLight, V(JN * 100 + 550 * math.cos(math.radians(ang)),
                                                         JE * 100 + 550 * math.sin(math.radians(ang)),
                                                         (JZ + 4.5) * 100))
    c = li.point_light_component
    c.set_editor_property('intensity', 30000.0)
    c.set_editor_property('attenuation_radius', 1500.0)
    c.set_editor_property('cast_shadows', False)
    c.set_light_color(unreal.LinearColor(1.0, 0.58, 0.25, 1))
    li.set_folder_path('Village/Lumieres')

# ---------------------------------------------------------------- 3. le puits dans le monde
w = ues.get_editor_world()
flux = unreal.EditorLevelUtils.add_level_to_world_with_transform(w, SL, unreal.LevelStreamingAlwaysLoaded, DECAL)
assert flux
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
RESULT = {'bouchon_triangles': bouchon, 'acteurs_retires': retires, 'dalles_decoupees': tailles,
          'identifiants': renommes, 'assets_copies': len(copies)}
