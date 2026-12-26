"""ENEMY-Acte1 -- test en jeu des boss : attaques jouees, degats, phase 2, mort, verrou de la fontaine.

Le heros est place devant le boss et soigne en continu. Sauvegarder Saved/SaveGames avant, puis la
restaurer (un boss vaincu est persiste).
"""
import unreal, asyncio

BPD = '/Game/Characters/Enemies/'


async def tester(cles, duree=18.0, distance=500.0):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.editor_request_begin_play()
    await asyncio.sleep(20)
    res = {}
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        hero = unreal.GameplayStatics.get_player_pawn(w, 0)
        attr = hero.get_editor_property('AttributeSetRef')
        pvmax = attr.call_method('GetStatValue', (unreal.Name('HealthMax'),))

        def pv():
            return attr.call_method('GetStatValue', (unreal.Name('HealthCurrent'),))

        def soigner():
            attr.call_method('SetStatValue', (unreal.Name('HealthCurrent'), pvmax))

        fontaine = None
        fc = unreal.load_class(None, '/Game/Systems/Save/BP_Fountain_Actor.BP_Fountain_Actor_C')
        for f in unreal.GameplayStatics.get_all_actors_of_class(w, fc):
            if str(f.get_editor_property('RequiredBossID')) == 'Boss_Fauve':
                fontaine = f
        if fontaine:
            res['_fontaine_cachee_avant'] = fontaine.get_editor_property('hidden')

        for cle in cles:
            r = res[cle] = {}
            try:
                cls = unreal.load_class(None, BPD + 'Boss/BP_Boss_%s.BP_Boss_%s_C' % (cle, cle))
                boss = unreal.GameplayStatics.get_all_actors_of_class(w, cls)[0]
                stats = [c for c in boss.get_components_by_class(unreal.ActorComponent)
                         if 'EnemyStats' in c.get_class().get_name()][0]
                sk = [c for c in boss.get_components_by_class(unreal.SkeletalMeshComponent)
                      if c.get_name() != 'CharacterMesh0'][0]
                p, f = boss.get_actor_location(), boss.get_actor_forward_vector()
                soigner()
                hero.set_actor_location(unreal.Vector(p.x + f.x * distance, p.y + f.y * distance, p.z), False, True)
                r['pv'] = stats.call_method('GetStatValue', (unreal.Name('HealthMax'),))
                for phase in (1, 2):
                    if phase == 2:
                        boss.call_method('ReceiveDamage', (r['pv'] * 0.6, None, None))
                    vus, degats, coups, dmin = {}, 0.0, 0, 1e9
                    t = 0.0
                    while t < duree:
                        soigner()
                        await asyncio.sleep(0.25)
                        t += 0.25
                        perdu = pvmax - pv()
                        if perdu > 0.5:
                            degats += perdu
                            coups += 1
                        m = sk.get_anim_instance().get_current_active_montage()
                        if m:
                            vus[m.get_name()] = vus.get(m.get_name(), 0) + 1
                        dmin = min(dmin, boss.get_distance_to(hero))
                    r['phase%d' % phase] = {'montages': sorted(vus), 'coups': coups, 'degats': round(degats),
                                            'dist_min': round(dmin),
                                            'chute': round(boss.get_actor_location().z - p.z)}
                boss.call_method('ReceiveDamage', (999999.0, None, None))
                r['mort'] = boss.get_editor_property('bIsDead')
                await asyncio.sleep(5)
                r['retire'] = boss not in unreal.GameplayStatics.get_all_actors_of_class(w, cls)
                if cle == 'Fauve' and fontaine:
                    r['fontaine_cachee_apres'] = fontaine.get_editor_property('hidden')
            except Exception as ex:
                r['erreur'] = repr(ex)[:300]
    finally:
        les.editor_request_end_play()
    return res
