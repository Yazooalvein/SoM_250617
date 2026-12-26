# Reimporte des creatures deja en place (NAMES), refait leurs ennemis, rebranche les points d'apparition, teste en jeu.
import unreal
R = "C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/auto/ue/"
eal = unreal.EditorAssetLibrary


async def run():
    for N in NAMES:
        eal.delete_asset("/Game/Characters/Enemies/Blueprints/BP_Enemy_" + N)
        exec(open(R + "import_mob.py", encoding="utf-8").read(), {"NAME": N})
    g = {"NAMES": NAMES, "call_tool": call_tool}
    exec(open(R + "c2_enemies.py", encoding="utf-8").read(), g)
    await g["run"]()
    if "Artificier" in NAMES:
        p = "/Game/Art/Mobs/Artificier/SK_Artificier"
        ref = lambda s: {"refPath": s + "." + s.split("/")[-1]}
        await call_tool("EditorToolset.SkeletalMeshToolset.SetMaterial", mesh=ref(p), slotName="M_Arme_SabreArtificier",
                        material=ref("/Game/Art/Weapons/MI_Arme_SabreArtificier"))
        eal.save_asset(p, only_if_is_dirty=False)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les.load_level("/Game/Maps/Test/L_Test_CendreSable")
    for a in eas.get_all_level_actors():
        N = a.get_actor_label()[6:]
        if a.get_actor_label().startswith("Spawn_") and N in NAMES:
            a.set_editor_property("enemy_class", eal.load_blueprint_class("/Game/Characters/Enemies/Blueprints/BP_Enemy_" + N))
            cap = unreal.get_default_object(a.get_editor_property("enemy_class")).get_editor_property("capsule_component")
            loc = a.get_actor_location(); loc.z = cap.get_editor_property("capsule_half_height") + 10
            a.set_actor_location(loc, False, False)
    les.save_current_level()
    h = {"SEULS": NAMES}
    exec(open(R + "c2_pie.py", encoding="utf-8").read(), h)
    h["OUT"] = "C:/Users/nmarc/AppData/Local/Temp/claude/c2_pie4.json"
    await h["run"]()
