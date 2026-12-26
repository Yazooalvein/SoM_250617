"""ENEMY-Acte1 -- controle en jeu de tous les points d'apparition : ennemi present et pose au sol.

A executer par execute_python avec L_Monde_Acte1 ouverte. Signale les ennemis disparus ou tombes.
"""
import unreal, asyncio


async def controler():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.editor_request_begin_play()
    await asyncio.sleep(20)
    res = {'points': 0, 'absents': [], 'deplaces': []}
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        cls = unreal.load_class(None, '/Game/Characters/Enemies/Blueprints/BP_EnemySpawnPoint.BP_EnemySpawnPoint_C')
        for p in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
            res['points'] += 1
            l = p.get_actor_location()
            qui = [p.get_path_name().split(':')[0].split('.')[-1], p.get_actor_label(),
                   int(l.x / 100), int(l.y / 100), int(l.z / 100)]
            e = p.get_editor_property('SpawnedEnemy')
            if e is None or not unreal.SystemLibrary.is_valid(e):
                res['absents'].append(qui)
            else:
                dz = (e.get_actor_location().z - l.z) / 100
                if dz < -5:
                    res['deplaces'].append(qui + [round(dz, 1)])
    finally:
        les.editor_request_end_play()
    return res
