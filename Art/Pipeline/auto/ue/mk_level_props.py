import unreal, json
# Cree /Game/Maps/Test/L_Test_Props_C2 : tous les props C2 sur un grand sol, ranges par famille (une rangee par famille), etiquette devant chacun.
# Collision : les meshes passent en "complex as simple" pour qu'on bute dessus comme en jeu. Lancer avec exec(compile(...), g).
log = {}
FAMILLES = [
    ("ROCHES", ["Prop_RocheGrosse", "Prop_RocheMoyenne", "Prop_AmasPierres", "Prop_Menhir", "Prop_RocheMousse"]),
    ("VEGETATION", ["Prop_ArbreVivantA", "Prop_ArbreVivantB", "Prop_ArbreMortA", "Prop_ArbreMortB", "Prop_Souche", "Prop_BuissonA", "Prop_BuissonB", "Prop_HerbeHaute", "Prop_Fleurs", "Prop_Fougere"]),
    ("ARCHITECTURE", ["Prop_PilierIntact", "Prop_PilierBrise", "Prop_PilierEnfoui", "Prop_ArcheRuine", "Prop_MurRuine", "Prop_DalleGravee", "Prop_StatueUsee"]),
    ("OBJETS", ["Prop_Caisse", "Prop_CaisseBrisee", "Prop_Tonneau", "Prop_TorcheMurale", "Prop_TorchePied", "Prop_Brasero", "Prop_Panneau", "Prop_CharretteCassee", "Prop_TasFoin", "Prop_TenteLambeaux"]),
]
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    path = "/Game/Maps/Test/L_Test_Props_C2"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        les.load_level(path)
        for a0 in list(eas.get_all_level_actors()):
            if a0.get_class().get_name() not in ("WorldSettings", "Brush"): eas.destroy_actor(a0)
    else:
        les.new_level(path)
    V = unreal.Vector; R = lambda p, y, r: unreal.Rotator(roll=r, pitch=p, yaw=y)
    spawn = lambda cls, loc, rot=R(0, 0, 0): eas.spawn_actor_from_class(cls, loc, rot)
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    y = 0.0; ymax_all = 0.0; xmax_all = 0.0; placed = []
    for fam, names in FAMILLES:
        meshes = []
        for n in names:
            sm = unreal.load_asset(f"/Game/Art/Props/SM_{n}")
            try:
                sm.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                unreal.EditorAssetLibrary.save_loaded_asset(sm)
            except Exception as e:
                log.setdefault("collision_ko", []).append(n)
            ext = sm.get_bounds().box_extent
            meshes.append((n, sm, ext.x * 2, ext.y * 2))
        depth = max(m[3] for m in meshes)
        t = spawn(unreal.TextRenderActor, V(-400, y + depth / 2, 40), R(0, 270, 0))
        t.text_render.set_text(fam); t.text_render.set_editor_property("world_size", 90.0); t.set_actor_label(f"Titre_{fam}")
        x = 0.0
        for n, sm, w, d in meshes:
            a = spawn(unreal.StaticMeshActor, V(x + w / 2, y + depth / 2, 0)); a.static_mesh_component.set_static_mesh(sm); a.set_actor_label(n)
            lab = spawn(unreal.TextRenderActor, V(x + w / 2, y - 60, 6), R(0, 270, 0))
            lab.text_render.set_text(n.replace("Prop_", "")); lab.text_render.set_editor_property("world_size", 28.0)
            lab.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER); lab.set_actor_label(f"Label_{n}")
            placed.append((n, round(x + w / 2), round(y + depth / 2)))
            x += w + 250.0
        xmax_all = max(xmax_all, x); y += depth + 500.0
    sol = spawn(unreal.StaticMeshActor, V(xmax_all / 2, y / 2 - 200, -21)); sol.static_mesh_component.set_static_mesh(cube)
    sol.set_actor_scale3d(V((xmax_all + 1600) / 100.0, (y + 1200) / 100.0, 0.4)); sol.set_actor_label("Sol_Collision")
    spawn(unreal.DirectionalLight, V(0, 0, 800), R(-50, 30, 0)); spawn(unreal.SkyLight, V(0, 0, 600)); spawn(unreal.SkyAtmosphere, V(0, 0, 0))
    spawn(unreal.PlayerStart, V(-700, -300, 100), R(0, 0, 0))
    les.save_current_level()
    log["ok"] = True; log["props"] = len(placed); log["taille_cm"] = [round(xmax_all), round(y)]
except Exception:
    import traceback
    log["error"] = traceback.format_exc()
open("C:/Users/nmarc/AppData/Local/Temp/claude/mk_level_props.json", "w").write(json.dumps(log))
