"""ENEMY-Acte1 -- pose les boss dans L_Monde_Acte1 avec leur declencheur d'arene. Relancable.

Fauve : a la fontaine de C4a (fontaine cachee tant qu'il vit). Artificier : poste imperial de C4b,
a la place du Knight "capitaine". Gardien : arene de C2b, a la place de Futur_Boss2.
Usage : L_Monde_Acte1 ouverte, execute_python avec exec(fichier).
"""
import unreal

BOSS = '/Game/Characters/Enemies/Boss/'
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary

# cle : (sous-niveau, x, y, z approximatif, yaw, echelle du declencheur, acteurs remplaces)
PLAN = {
    'Fauve': ('SL_C4a', 116500.0, -10000.0, 2200.0, -45.0, 3.0, []),
    'Artificier': ('SL_C4b', None, None, None, 0.0, 3.0, ['Spawn_Knight_141_0']),
    'Gardien': ('SL_C2b', 50700.0, 15160.0, 6600.0, 180.0, 3.5, ['Futur_Boss2']),
}


def acteurs():
    return {(a.get_path_name().split(':')[0].split('.')[-1], a.get_actor_label()): a
            for a in eas.get_all_level_actors()}


def sol(x, y, z, ignorer):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    h = unreal.SystemLibrary.line_trace_single(
        w, unreal.Vector(x, y, z + 800), unreal.Vector(x, y, z - 1500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False, ignorer, unreal.DrawDebugTrace.NONE, True)
    return None if h is None else h.to_tuple()[5].z


res, paquets = {}, []
for cle, (niveau, x, y, z, yaw, ech, vieux) in PLAN.items():
    tous = acteurs()
    if x is None:
        repere = tous.get((niveau, vieux[0])) or tous.get((niveau, 'Boss_' + cle))
        l = repere.get_actor_location()
        x, y, z = l.x, l.y, l.z
    for nom in vieux + ['Boss_' + cle, 'Arene_' + cle]:
        a = tous.get((niveau, nom))
        if a:
            eas.destroy_actor(a)
    les.set_current_level_by_name(niveau)
    classe = eal.load_blueprint_class(BOSS + 'BP_Boss_' + cle)
    cdo = unreal.get_default_object(classe)
    demi = cdo.get_editor_property('capsule_component').get_editor_property('capsule_half_height')
    zs = sol(x, y, z, [])
    # releve du sol autour, pour juger si l'arene est plate
    autour = [sol(x + dx, y + dy, z, []) for dx, dy in ((600, 0), (-600, 0), (0, 600), (0, -600))]
    boss = eas.spawn_actor_from_class(classe, unreal.Vector(x, y, (zs if zs is not None else z) + demi + 10),
                                      unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    boss.set_actor_label('Boss_' + cle)
    boss.set_folder_path('Gameplay/Boss')
    decl = eas.spawn_actor_from_class(eal.load_blueprint_class(BOSS + 'BP_BossArenaTrigger'),
                                      unreal.Vector(x, y, (zs if zs is not None else z) + 200), unreal.Rotator())
    decl.set_actor_scale3d(unreal.Vector(ech, ech, 2.0))
    decl.set_editor_property('Boss', boss)
    decl.set_actor_label('Arene_' + cle)
    decl.set_folder_path('Gameplay/Boss')
    res[cle] = {'sol': None if zs is None else round(zs), 'denivele_autour': [None if v is None else round(v - zs) for v in autour] if zs is not None else None,
                'dans': boss.get_path_name().split(':')[0].split('.')[-1]}
    paquets.append(boss.get_outermost())

f = acteurs()[('SL_C4a', 'F_C4a')]
f.modify()
f.set_editor_property('RequiredBossID', 'Boss_Fauve')
res['enregistre'] = unreal.EditorLoadingAndSavingUtils.save_packages(paquets, False)
RESULT = res
