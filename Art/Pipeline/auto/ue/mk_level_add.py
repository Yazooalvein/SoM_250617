import unreal, json
# Ajoute des zones de mobs a L_Test_Bestiaire SANS rien detruire (mk_level.py reconstruit toute la map). ZONES = [(Nom, ecart_entre_clips_cm), ...] ; la zone d'index zi est a x = zi * 1800.
# Saute les zones deja presentes (acteur Sol_<Nom>) ; agrandit Sol_Collision pour couvrir toutes les zones.
log = {}
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    eal = unreal.EditorAssetLibrary
    les.load_level("/Game/Maps/Test/L_Test_Bestiaire")
    actors = list(eas.get_all_level_actors())
    labels = {a.get_actor_label(): a for a in actors}
    plane = unreal.load_asset("/Engine/BasicShapes/Plane")
    V = unreal.Vector
    R = lambda p, y, r: unreal.Rotator(roll=r, pitch=p, yaw=y)
    spawn = lambda cls, loc, rot=R(0, 0, 0): eas.spawn_actor_from_class(cls, loc, rot)
    zi0 = len([l for l in labels if l.startswith("Sol_") and l != "Sol_Collision"])
    added = []
    for k, (N, gap) in enumerate(ZONES):
        if f"Sol_{N}" in labels: continue
        zi = zi0 + len(added)
        clips = sorted(a.split("/")[-1].split(".")[0] for a in eal.list_assets(f"/Game/Art/Mobs/{N}", recursive=False, include_folder=False) if a.split("/")[-1].startswith("A_"))
        sk = unreal.load_asset(f"/Game/Art/Mobs/{N}/SK_{N}")
        n = len(clips); width = n * gap + 400; x = zi * 1800.0
        fl = spawn(unreal.StaticMeshActor, V(x + 500, 0, 0)); fl.static_mesh_component.set_static_mesh(plane); fl.set_actor_scale3d(V(12, width / 100.0, 1)); fl.set_actor_label(f"Sol_{N}")
        t = spawn(unreal.TextRenderActor, V(x - 150, 0, 260), R(0, 180, 0))
        t.text_render.set_text(f"ZONE {zi+1} : {N}  ({n} clips)"); t.text_render.set_editor_property("world_size", 70.0)
        t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER); t.set_actor_label(f"Titre_{N}")
        for ci, c in enumerate(clips):
            y = (ci - (n - 1) / 2.0) * gap
            a = spawn(unreal.SkeletalMeshActor, V(x + 500, y, 0)); comp = a.skeletal_mesh_component
            comp.set_skeletal_mesh_asset(sk)
            d = unreal.SingleAnimationPlayData()
            d.set_editor_property("anim_to_play", unreal.load_asset(f"/Game/Art/Mobs/{N}/{c}"))
            d.set_editor_property("saved_looping", True); d.set_editor_property("saved_playing", True)
            d.set_editor_property("saved_position", 0.0); d.set_editor_property("saved_play_rate", 1.0)
            comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE); comp.set_editor_property("animation_data", d)
            comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            a.set_actor_label(f"{N}_{c}")
            lab = spawn(unreal.TextRenderActor, V(x + 150, y, 8), R(0, 180, 0))
            lab.text_render.set_text(c.replace("A_", "", 1)); lab.text_render.set_editor_property("world_size", 18.0 if gap < 300 else 36.0)
            lab.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER); lab.set_actor_label(f"Label_{N}_{c}")
        added.append((N, zi, n))
    total = zi0 + len(added)
    sc = labels.get("Sol_Collision")
    if sc:   # couvre x de -2000 a (total*1800 + 2000)
        xmax = total * 1800.0 + 2000.0
        sc.set_actor_location(V((xmax - 2000.0) / 2.0, 0, -21), False, False)
        sc.set_actor_scale3d(V((xmax + 2000.0) / 100.0, 56, 0.4))
    les.save_current_level()
    log["ajoutees"] = added; log["zones_total"] = total
except Exception:
    import traceback
    log["error"] = traceback.format_exc()
open("C:/Users/nmarc/AppData/Local/Temp/claude/mk_level_add.json", "w").write(json.dumps(log))
