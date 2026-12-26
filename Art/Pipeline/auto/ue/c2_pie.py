# Test en jeu : heros place devant chaque ennemi de L_Test_CendreSable ; releve approche, montage d'attaque, capture.
import unreal, json, asyncio

OUT = "C:/Users/nmarc/AppData/Local/Temp/claude/c2_pie.json"


async def run():
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    res = {}
    les.editor_request_begin_play()
    await asyncio.sleep(8)
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    base = unreal.load_class(None, "/Game/Characters/Enemies/Blueprints/BP_Enemy_Base.BP_Enemy_Base_C")
    enemies = {e.get_class().get_name()[9:-2]: e for e in unreal.GameplayStatics.get_all_actors_of_class(w, base)}
    res["apparus"] = sorted(enemies)
    hero = unreal.GameplayStatics.get_player_pawn(w, 0)
    for N in globals().get("SEULS", list(enemies)):
        e = enemies[N]
        try:
            p = e.get_actor_location()
            f = e.get_actor_forward_vector()
            hero.set_actor_location(unreal.Vector(p.x + f.x * 420, p.y + f.y * 420, 120), False, True)
            d = hero.get_actor_location() - p
            pc = unreal.GameplayStatics.get_player_controller(w, 0)
            yaw = unreal.MathLibrary.find_look_at_rotation(hero.get_actor_location(), p)
            pc.set_control_rotation(unreal.Rotator(roll=0, pitch=-12, yaw=yaw.yaw))
            sk = [c for c in e.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() != "CharacterMesh0"][0]
            montages, dmin, shot = set(), 9999.0, False
            for i in range(30):
                await asyncio.sleep(0.2)
                if i == 6:
                    unreal.SystemLibrary.execute_console_command(w, f"HighResShot 960x540 filename=C:/Users/nmarc/AppData/Local/Temp/claude/pie_{N}.png")
                m = sk.get_anim_instance().get_current_active_montage()
                if m:
                    montages.add(m.get_name())
                dmin = min(dmin, e.get_distance_to(hero))
            res[N] = {"montages": sorted(montages), "dist_min": round(dmin), "z": round(e.get_actor_location().z)}
        except Exception as ex:
            res[N] = {"erreur": repr(ex)[:300]}
        open(OUT, "w").write(json.dumps(res, indent=1))
    les.editor_request_end_play()
    open(OUT, "w").write(json.dumps(res, indent=1))
