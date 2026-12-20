import unreal, json
log = {}
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    eal = unreal.EditorAssetLibrary
    path = "/Game/Maps/Test/L_Test_Bestiaire"
    les.load_level(path)
    for a0 in list(eas.get_all_level_actors()):
        if a0.get_class().get_name() not in ("WorldSettings", "Brush"): eas.destroy_actor(a0)
    zones = [("Loup", 170), ("Taupe", 170), ("Blob", 170), ("Chauvesouris", 220), ("Boss2", 480), ("KidGoblin", 170)]
    plane = unreal.load_asset("/Engine/BasicShapes/Plane")
    V = unreal.Vector
    R = lambda p, y, r: unreal.Rotator(roll=r, pitch=p, yaw=y)
    def spawn(cls, loc, rot=R(0, 0, 0)):
        return eas.spawn_actor_from_class(cls, loc, rot)
    X0 = 0.0
    for zi, (N, gap) in enumerate(zones):
        clips = sorted(a.split("/")[-1].split(".")[0] for a in eal.list_assets(f"/Game/Art/Mobs/{N}", recursive=False, include_folder=False) if a.split("/")[-1].startswith("A_"))
        sk = unreal.load_asset(f"/Game/Art/Mobs/{N}/SK_{N}")
        n = len(clips)
        width = n * gap + 400
        x = zi * 1800.0
        fl = spawn(unreal.StaticMeshActor, V(x + 500, 0, 0))
        fl.static_mesh_component.set_static_mesh(plane)
        fl.set_actor_scale3d(V(12, width / 100.0, 1))
        fl.set_actor_label(f"Sol_{N}")
        t = spawn(unreal.TextRenderActor, V(x - 150, 0, 260), R(0, 180, 0))
        t.text_render.set_text(f"ZONE {zi+1} : {N}  ({n} clips)")
        t.text_render.set_editor_property("world_size", 70.0)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        t.set_actor_label(f"Titre_{N}")
        for ci, c in enumerate(clips):
            y = (ci - (n - 1) / 2.0) * gap
            a = spawn(unreal.SkeletalMeshActor, V(x + 500, y, 70 if N == "Chauvesouris" else 0), R(0, 0, 0))  # volant : altitude de vol simulee
            comp = a.skeletal_mesh_component
            comp.set_skeletal_mesh_asset(sk)
            anim = unreal.load_asset(f"/Game/Art/Mobs/{N}/{c}")
            # lecture en boucle reglee sur le composant (set_animation/play seuls ne survivent pas au PIE)
            d = unreal.SingleAnimationPlayData()
            d.set_editor_property("anim_to_play", anim)
            d.set_editor_property("saved_looping", True)
            d.set_editor_property("saved_playing", True)
            d.set_editor_property("saved_position", 0.0)
            d.set_editor_property("saved_play_rate", 1.0)
            comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            comp.set_editor_property("animation_data", d)
            comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            a.set_actor_label(f"{N}_{c}")
            lab = spawn(unreal.TextRenderActor, V(x + 150, y, 8), R(0, 180, 0))
            lab.text_render.set_text(c.replace("A_", "", 1))
            lab.text_render.set_editor_property("world_size", 18.0 if gap < 300 else 36.0)
            lab.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            lab.set_actor_label(f"Label_{N}_{c}")
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    sol = spawn(unreal.StaticMeshActor, V(4800, 0, -21))  # sol solide sous toute la map (les plans de zone n'ont pas de collision)
    sol.static_mesh_component.set_static_mesh(cube)
    sol.set_actor_scale3d(V(135, 56, 0.4))
    sol.set_actor_label("Sol_Collision")
    spawn(unreal.DirectionalLight, V(0, 0, 800), R(-50, 30, 0))
    spawn(unreal.SkyLight, V(0, 0, 600))
    spawn(unreal.SkyAtmosphere, V(0, 0, 0))
    spawn(unreal.PlayerStart, V(-800, 0, 100), R(0, 0, 0))
    les.save_current_level()
    log["ok"] = True
except Exception as e:
    import traceback
    log["error"] = traceback.format_exc()
open("C:/Users/nmarc/AppData/Local/Temp/claude/mk_level.json", "w").write(json.dumps(log))
