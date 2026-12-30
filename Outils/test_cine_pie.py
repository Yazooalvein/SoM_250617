"""Filme en PIE l'eveil face au Gardien et la chute de F2, dans Saved/Recordings.

Sauvegarder Saved/SaveGames avant, puis restaurer : la scene debloque ShadowDash et enregistre.
"""
import unreal, asyncio

R = 'SceneCaptureToolset.SceneCaptureToolset.'
BG = '/Game/Characters/Enemies/Boss/BP_Boss_Gardien.BP_Boss_Gardien_C'


async def filmer(call_tool, scene):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.editor_request_begin_play()
    await asyncio.sleep(25)
    res = {'journal': []}
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        hero = unreal.GameplayStatics.get_player_pawn(w, 0)
        attr = hero.get_editor_property('AttributeSetRef')
        pvmax = attr.call_method('GetStatValue', (unreal.Name('HealthMax'),))
        soigner = lambda: attr.call_method('SetStatValue', (unreal.Name('HealthCurrent'), pvmax))

        def tous(chemin):
            return unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, chemin))

        async def demarrer():
            x = await call_tool(R + 'StartViewportRecording', options={'source': 'GameViewport', 'world': {'refPath': w.get_path_name()}})
            return x.get('recordingId') if isinstance(x, dict) else x

        async def arreter(rid):
            return str(await call_tool(R + 'StopViewportRecording', recordingId=rid))[:400]

        if scene == 'gardien':
            corr = [c for c in hero.get_components_by_class(unreal.ActorComponent) if 'CorruptionComponent' in c.get_class().get_name()][0]
            monde = hero.get_editor_property('WorldState')
            hero.set_actor_location(unreal.Vector(50700, 15760, 7000), False, True)    # le sous-niveau se charge a l'approche
            for _ in range(20):
                soigner()
                await asyncio.sleep(0.5)
                if tous(BG): break
            boss = tous(BG)
            if not boss:
                res['erreur'] = 'Gardien absent (deja vaincu dans la sauvegarde ?)'
                return res
            boss = boss[0]
            res['deja_eveille'] = monde.call_method('IsFeatureUnlocked', (unreal.Name('ShadowDash'),))
            p, f = boss.get_actor_location(), boss.get_actor_forward_vector()
            soigner()
            hero.set_actor_location(unreal.Vector(p.x + f.x * 550, p.y + f.y * 550, p.z), False, True)
            hero.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(hero.get_actor_location(), p), False)
            for _ in range(16):
                soigner()
                await asyncio.sleep(0.25)
            res['rencontre'] = boss.get_editor_property('bEncounterActive')
            stats = [c for c in boss.get_components_by_class(unreal.ActorComponent) if 'EnemyStats' in c.get_class().get_name()][0]
            rid = await demarrer()
            soigner()
            boss.call_method('ReceiveDamage', (stats.call_method('GetStatValue', (unreal.Name('HealthMax'),)) * 0.55, None, None))
            t = 0.0
            while t < 12.0:
                await asyncio.sleep(0.5)
                if not corr.get_editor_property('bAwakening') and t > 3.0: soigner()
                t += 0.5
                anim = hero.get_editor_property('Mesh').get_anim_instance().get_current_active_montage()
                cible = unreal.GameplayStatics.get_player_controller(w, 0).get_view_target()
                res['journal'].append((t, anim.get_name() if anim else '', cible.get_class().get_name()[:12],
                                       corr.get_editor_property('bAwakening'), round(hero.get_distance_to(boss))))
            for cote in (1, -1, 1):      # dash d ombre en jeu, apres la scene
                soigner()
                c = hero.get_control_rotation()
                d = unreal.MathLibrary.get_right_vector(c)
                corr.call_method('TryShadowDash', (unreal.Vector(d.x * cote, d.y * cote, 0), True))
                await asyncio.sleep(1.2)
            res['video'] = await arreter(rid)
        elif scene == 'purif':
            cine = tous('/Game/Systems/Story/Purif/BP_CinePurification.BP_CinePurification_C')
            hero.set_actor_location(unreal.Vector(6590, 1800, -2900), False, True)
            for _ in range(20):
                soigner()
                await asyncio.sleep(0.5)
                if cine: break
                cine = tous('/Game/Systems/Story/Purif/BP_CinePurification.BP_CinePurification_C')
            if not cine:
                res['erreur'] = 'BP_CinePurification absent'
                return res
            await asyncio.sleep(3)
            soigner()
            rid = await demarrer()
            hero.get_editor_property('WorldState').call_method('MarkBossDefeated', (cine[0].get_editor_property('BossID'),))
            for _ in range(42):
                soigner()
                await asyncio.sleep(0.5)
                res['journal'].append(unreal.GameplayStatics.get_player_controller(w, 0).get_view_target().get_class().get_name()[:14])
            res['video'] = await arreter(rid)
        else:
            sol = tous('/Game/Systems/World/BP_CollapseFloor.BP_CollapseFloor_C')[0]
            soigner()
            p = sol.get_actor_location()
            hero.set_actor_location(unreal.Vector(p.x - 400, p.y, p.z + 100), False, True)
            await asyncio.sleep(4)
            rid = await demarrer()
            sol.call_method('LancerCinematique')
            await asyncio.sleep(16)
            res['video'] = await arreter(rid)
    finally:
        les.editor_request_end_play()
    return res
