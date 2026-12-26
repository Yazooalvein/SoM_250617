# Fait du bestiaire cendre / sable des ennemis de TEST : materiau, montages, ABP, BP (copie de BP_Enemy_Sporgnon / Dardelle).
# Execute par execute_python (globals NAMES, call_tool fourni par l'outil).
import unreal, json, traceback
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
AL = unreal.AnimationLibrary
BPD = "/Game/Characters/Enemies/Blueprints"
NOTIF = "/Game/Characters/Enemies/Animations/"
DATA = "/Game/Characters/Enemies/Data/"

# nom : (nom affiche, vitesse, table de stats, boss)
CFG = {
    "FauveObsidienne": ("Fauve rayé", 320, "DT_Prog_Boss1", True), "Artificier": ("Artificier", 300, "DT_Prog_Boss1", True),
    "DroneBraise": ("Drone", 300, "DT_Prog_Dardelle", False), "Dardecendre": ("Dardecendre", 260, "DT_Prog_Sporgnon", False),
    "Calebrasille": ("Calebrasille", 230, "DT_Prog_Sporgnon", False), "Faucharde": ("Faucharde", 330, "DT_Prog_Sporgnon", False),
    "PiafPillard": ("Piaf pillard", 280, "DT_Prog_Sporgnon", False), "Cuirasablon": ("Cuirasablon", 240, "DT_Prog_Sporgnon", False),
    "Braisillon": ("Braisillon", 220, "DT_Prog_Sporgnon", False), "Grondver": ("Grondver", 180, "DT_Prog_Sporgnon", False),
    "GobelinCendre": ("Gobelin", 320, "DT_Prog_Sporgnon", False),
}


def montage(d, N, nom, clip, notify=None, event=None):
    path = f"{d}/AM_{N}_{nom}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    seq = eal.load_asset(f"{d}/A_{N}_{clip}")
    f = unreal.AnimMontageFactory()
    f.set_editor_property("source_animation", seq)
    f.set_editor_property("target_skeleton", seq.get_editor_property("skeleton"))
    m = at.create_asset(f"AM_{N}_{nom}", d, unreal.AnimMontage, f)
    if notify:
        if "Enemy" not in [str(t) for t in AL.get_animation_notify_track_names(m)]:
            AL.add_animation_notify_track(m, "Enemy")
        n = AL.add_animation_notify_event(m, "Enemy", 20 / 30.0, eal.load_blueprint_class(NOTIF + notify))
        if event:
            n.set_editor_property("EventName", event)
    if nom == "Death":
        m.set_editor_property("enable_auto_blend_out", False)
    eal.save_asset(path, only_if_is_dirty=False)
    return m


def subobjects(bp):
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    out = {}
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        data = lib.get_data(h)
        o = lib.get_object_for_blueprint(data, bp)
        if o:
            out[str(lib.get_variable_name(data))] = o
    return out


def build(N):
    nom, vit, table, boss = CFG[N]
    d = f"/Game/Art/Mobs/{N}"
    log = {}
    sk = eal.load_asset(f"{d}/SK_{N}")
    am_att = montage(d, N, "Attack", "Attack", "AN_EnemyContactHit")
    am_hit = montage(d, N, "Hit", "Hit")
    am_death = montage(d, N, "Death", "Death")
    am_shoot = montage(d, N, "Shoot", "Attack", "AN_EnemyEvent", "Shoot") if N == "DroneBraise" else None

    abp = f"{d}/ABP_{N}"
    if not eal.does_asset_exist(abp):
        a = eal.duplicate_asset("/Game/Art/Mobs/Sporgnon/ABP_Sporgnon", abp)
        a.set_editor_property("target_skeleton", sk.get_editor_property("skeleton"))

    src = "BP_Enemy_Dardelle" if N == "DroneBraise" else "BP_Enemy_Sporgnon"
    path = f"{BPD}/BP_Enemy_{N}"
    bp = eal.load_asset(path) if eal.does_asset_exist(path) else eal.duplicate_asset(f"{BPD}/{src}", path)
    log["bp"] = path
    return log


def regler(N):
    """Apres l'ecriture du graphe de l'ABP : reglages du BP."""
    nom, vit, table, boss = CFG[N]
    d = f"/Game/Art/Mobs/{N}"
    path = f"{BPD}/BP_Enemy_{N}"
    bp = eal.load_asset(path)
    sk = eal.load_asset(f"{d}/SK_{N}")
    b = sk.get_bounds()
    W, D, H = b.box_extent.x * 2, b.box_extent.y * 2, b.box_extent.z * 2
    rayon = max(30.0, min(110.0, (W + D) / 4 * 0.85))
    demi = max(rayon, H / 2)
    cdo = unreal.get_default_object(eal.load_blueprint_class(path))
    so = subobjects(bp)
    mesh = so["SkeletalMesh"]
    mesh.set_editor_property("skeletal_mesh_asset", sk)
    mesh.set_editor_property("anim_class", eal.load_blueprint_class(f"{d}/ABP_{N}"))
    cap = cdo.get_editor_property("capsule_component")
    cap.set_editor_property("capsule_radius", rayon)
    cap.set_editor_property("capsule_half_height", demi)
    mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -demi))
    mesh.set_editor_property("relative_rotation", unreal.Rotator(roll=0, pitch=0, yaw=-90))
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed", vit)
    portee = max(rayon + D / 2 + 60, rayon + 140)
    cdo.set_editor_property("enemy_name", unreal.Text(nom))
    cdo.set_editor_property("attack_radius", portee)
    cdo.set_editor_property("contact_hit_range", portee + 20)
    cdo.set_editor_property("lock_dot_offset", H * 0.1)
    for p, a in (("attack_montage", "Attack"), ("hit_montage", "Hit"), ("death_montage", "Death")):
        cdo.set_editor_property(p, eal.load_asset(f"{d}/AM_{N}_{a}"))
    if boss:
        cdo.set_editor_property("hit_montage", None)      # poise : les boss ne sont pas interrompus
        cdo.set_editor_property("knockback_strength", 0.0)

    def pattern(nom_p, mini, maxi, cd, am):
        s = cdo.get_editor_property("patterns")[0].copy()
        s.import_text(f'(PatternName_2_5FCBB702423A4F34B165C3BBE50CADAA="{nom_p}",RangeMin_4_F792745A47F61D808B958CA57D4B75FA={mini},'
                      f'RangeMax_6_A39EC5FD4133A146849A4A93D929FD69={maxi},Cooldown_8_4E37253942A8B645FA665FA7DFFF74B6={cd},'
                      f'Weight_10_73337F2A4B4183B3763107AC5B54A7C6=2,MinPhase_12_C4AB016B459F3975C8397F8D849377C0=1,'
                      f'PlayRate_14_5349C51A4D32A00B8430BFAFF5D20694=1,Montage_16_D2246D284D7225D999EAAFB4EA1B23C8="{am}")')
        return s

    def chemin(a):
        return f"/Script/Engine.AnimMontage'{d}/AM_{N}_{a}.AM_{N}_{a}'"
    pats = [pattern("Attaque", 0, portee, 1.6 if not boss else 1.2, chemin("Attack"))]
    if N == "DroneBraise":
        pats.append(pattern("Tir", 250, 1000, 3.5, chemin("Shoot")))
    cdo.set_editor_property("patterns", pats)

    log = {}
    for k, o in so.items():
        if k.startswith("EnemyStats"):
            o.set_editor_property("progression_table", eal.load_asset(DATA + table))
        if k.startswith("Widget_HealthBar"):
            o.set_editor_property("relative_location", unreal.Vector(0, 0, H - demi + 35))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_asset(path, only_if_is_dirty=False)
    cdo = unreal.get_default_object(eal.load_blueprint_class(path))
    log.update({"capsule": [round(rayon), round(demi)], "mesh": subobjects(bp)["SkeletalMesh"].get_editor_property("skeletal_mesh_asset").get_name(),
                "patterns": len(cdo.get_editor_property("patterns"))})
    return log


def abp_dsl(N):
    d = f"/Game/Art/Mobs/{N}"
    p = lambda c: f"{d}/A_{N}_{c}.A_{N}_{c}"
    return (f"(animgraph `AnimGraph`\n  (bind Hop (`SequencePlayer` :`Sequence` {p('Walk')}))\n  (bind Idle (`SequencePlayer` :`Sequence` {p('Idle')}))\n"
            "  (bind Locomotion (`TwoWayBlend` :`A` Idle :`B` Hop :`Alpha` (`KismetMathLibrary.MapRangeClamped` (`self.Speed`) 0.0 100.0 0.0 1.0)))\n"
            "  (bind Montages (`Slot` :`Source` Locomotion))\n  (bind Root_0 (`Root` :`Result` Montages)))\n")


async def run():
    res = {}
    for N in NAMES:
        try:
            r = build(N)
            d = f"/Game/Art/Mobs/{N}"
            ref = lambda a: {"refPath": f"{d}/{a}.{a}"}
            await call_tool("EditorToolset.SkeletalMeshToolset.SetMaterial", mesh=ref(f"SK_{N}"), slotName=f"M_{N}", material=ref(f"MI_{N}"))
            eal.save_asset(f"{d}/SK_{N}", only_if_is_dirty=False)
            sk = eal.load_asset(f"{d}/SK_{N}")
            r["mat"] = [m.material_interface.get_name() if m.material_interface else None for m in sk.get_editor_property("materials")]
            w = await call_tool("AnimBlueprintToolset.AnimBlueprintDslToolset.Write", assetPath=f"{d}/ABP_{N}.ABP_{N}", dsl=abp_dsl(N))
            r["abp"] = str(w)[-400:]
            unreal.BlueprintEditorLibrary.compile_blueprint(eal.load_asset(f"{d}/ABP_{N}"))
            eal.save_asset(f"{d}/ABP_{N}", only_if_is_dirty=False)
            r.update(regler(N))
        except Exception:
            r = {"error": traceback.format_exc()[-900:]}
        res[N] = r
        open("C:/Users/nmarc/AppData/Local/Temp/claude/c2_enemies.json", "w").write(json.dumps(res, indent=1))
