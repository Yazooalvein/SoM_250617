"""ENEMY-Acte1 -- test en jeu des mobs places : un exemplaire de chaque type.

Pour chacun : le heros est pose devant, on releve s'il approche et perd des PV, puis on lui inflige des
degats (un petit coup, puis un coup mortel) et on verifie qu'il meurt et laisse son orbe d'Essence.
A executer par execute_python avec L_Monde_Acte1 ouverte ; sauvegarder Saved/SaveGames avant.
"""
import unreal, asyncio

BPD = '/Game/Characters/Enemies/Blueprints/'


async def tester(types):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.editor_request_begin_play()
    await asyncio.sleep(12)
    res = {}
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        base = unreal.load_class(None, BPD + 'BP_Enemy_Base.BP_Enemy_Base_C')
        orbe = unreal.load_class(None, '/Game/Systems/Essence/BP_EssenceOrb.BP_EssenceOrb_C') if \
            unreal.EditorAssetLibrary.does_asset_exist('/Game/Systems/Essence/BP_EssenceOrb') else None
        ennemis = unreal.GameplayStatics.get_all_actors_of_class(w, base)
        res['_vivants'] = len(ennemis)
        hero = unreal.GameplayStatics.get_player_pawn(w, 0)
        attr = hero.get_editor_property('AttributeSetRef')

        def pv_heros():
            return attr.call_method('GetStatValue', (unreal.Name('HealthCurrent'),))

        def stat(e, nom):
            c = [c for c in e.get_components_by_class(unreal.ActorComponent) if 'EnemyStats' in c.get_class().get_name()][0]
            return c.call_method('GetStatValue', (unreal.Name(nom),))

        for n in types:
            r = res[n] = {}
            try:
                e = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, base)   # liste relue : les morts sortent
                     if x.get_class().get_name() == 'BP_Enemy_%s_C' % n][0]
                pvmax = attr.call_method('GetStatValue', (unreal.Name('HealthMax'),))
                attr.call_method('SetStatValue', (unreal.Name('HealthCurrent'), pvmax))
                p, f = e.get_actor_location(), e.get_actor_forward_vector()
                hero.set_actor_location(unreal.Vector(p.x + f.x * 350, p.y + f.y * 350, p.z + 60), False, True)
                avant, dmin, bas = pv_heros(), 99999.0, pvmax
                for _ in range(30):
                    await asyncio.sleep(0.2)
                    dmin = min(dmin, e.get_distance_to(hero))
                    bas = min(bas, pv_heros())
                r.update(niveau=e.get_editor_property('EnemyLevel'), dist_min=round(dmin),
                         degats_au_heros=round(avant - bas, 1), dz=round(e.get_actor_location().z - hero.get_actor_location().z))
                pv = stat(e, 'HealthCurrent')
                r.update(pv=pv, essence=stat(e, 'EssenceDrop'), drop_id=str(e.get_editor_property('DropID')))
                e.call_method('ReceiveDamage', (10.0, None, None))
                r['perd_des_pv'] = stat(e, 'HealthCurrent') < pv
                nb = len(unreal.GameplayStatics.get_all_actors_of_class(w, orbe)) if orbe else None
                e.call_method('ReceiveDamage', (999999.0, None, None))
                r['mort'] = e.get_editor_property('bIsDead')
                await asyncio.sleep(3.5)
                r['retire'] = not unreal.SystemLibrary.is_valid(e)
                if orbe:
                    r['orbes_en_plus'] = len(unreal.GameplayStatics.get_all_actors_of_class(w, orbe)) - nb
            except Exception as ex:
                r['erreur'] = repr(ex)[:300]
    finally:
        les.editor_request_end_play()
    return res
