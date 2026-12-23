# UE (execute_python) : import des V2 dans /Game/Art/_V2/ + carte de comparaison L_Test_V2 (V1 a gauche, V2 a droite).
# Ne modifie aucun asset V1. Materiau M_V2_PBR : PBR + lueur des zones violettes (cristaux, veines mana).
import unreal, os, json

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
R = "/Game/Art/_V2"
HERE = "C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/auto/v2"
B = "C:/AI/Blender"
log = {}

PROPS = ["DalleGravee", "RocheMoyenne", "RocheMousse", "PilierIntact", "PilierBrise", "ArcheRuine", "MurRuine", "Menhir", "StatueUsee", "Tonneau",
         "CharretteCassee", "FontaineSacree", "FontaineCorrompue",
         "RocheGrosse", "AmasPierres", "Souche", "PilierEnfoui", "Caisse", "CaisseBrisee", "TorcheMurale", "TorchePied", "Brasero", "Panneau", "TasFoin", "TenteLambeaux"]
VEG = ["ArbreVivantA", "ArbreVivantB", "ArbreMortA", "ArbreMortB", "BuissonA", "BuissonB", "HerbeHaute", "Fleurs", "Fougere"]
ARMES = [("Arme_EpeeBronze1M", "Arme_EpeeBronze1M_N2"), ("Hache1H", "Hache1H_N2"), ("Arme_Arc", "Arme_Arc_N2"), ("Arme_Fouet", "Arme_Fouet_N2"),
         ("Arme_JavelotAbime", "Arme_JavelotAbime_N2"), ("Arme_Epee2M", "Arme_Epee2M_N2"), ("Arme_Hache2M", "Arme_Hache2M_N2"), ("Arme_Fleche", "Arme_Fleche_N2")]


def tex(path, name, dest, kind):
    t = unreal.AssetImportTask()
    t.filename = path; t.destination_path = dest; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    at.import_asset_tasks([t])
    a = eal.load_asset(f"{dest}/{name}")
    if kind == "N":
        a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("flip_green_channel", True); a.set_editor_property("srgb", False)
    elif kind == "ORM":
        a.set_editor_property("srgb", False); a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    eal.save_asset(f"{dest}/{name}", only_if_is_dirty=False)
    return a


def master():
    p = f"{R}/M_V2_PBR"
    if eal.does_asset_exist(p): return eal.load_asset(p)
    m = at.create_asset("M_V2_PBR", R, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("two_sided", True)
    base = {"BaseColor": ("/Engine/EngineResources/WhiteSquareTexture", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
            "Normal": ("/Engine/EngineMaterials/DefaultNormal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
            "ORM": (f"{R}/T_V2_ORM_Defaut", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)}
    n = {}
    for i, (nom, (path, st)) in enumerate(base.items()):
        e = lib.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, -400 + 260 * i)
        e.set_editor_property("parameter_name", nom); e.set_editor_property("texture", eal.load_asset(path)); e.set_editor_property("sampler_type", st)
        n[nom] = e
    glow = lib.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 420)
    glow.set_editor_property("parameter_name", "Glow"); glow.set_editor_property("default_value", 1.2)
    c = lib.create_material_expression(m, unreal.MaterialExpressionCustom, -350, 300)
    c.set_editor_property("code", "float v = saturate((min(BC.r, BC.b) - BC.g - 0.04) * 8);\nreturn v * G * BC;")
    c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for nom in ("BC", "G"):
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", nom); ins.append(ci)
    c.set_editor_property("inputs", ins)
    lib.connect_material_expressions(n["BaseColor"], "RGB", c, "BC"); lib.connect_material_expressions(glow, "", c, "G")
    lib.connect_material_property(n["BaseColor"], "RGB", MP.MP_BASE_COLOR)
    lib.connect_material_property(n["Normal"], "RGB", MP.MP_NORMAL)
    lib.connect_material_property(n["ORM"], "R", MP.MP_AMBIENT_OCCLUSION)
    lib.connect_material_property(n["ORM"], "G", MP.MP_ROUGHNESS)
    lib.connect_material_property(n["ORM"], "B", MP.MP_METALLIC)
    lib.connect_material_property(c, "", MP.MP_EMISSIVE_COLOR)
    lib.recompile_material(m); eal.save_asset(p, only_if_is_dirty=False)
    return m


def inst(name, dest, textures, glow=None):
    p = f"{dest}/{name}"
    mi = eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", M)
    for k, v in textures.items(): lib.set_material_instance_texture_parameter_value(mi, k, v)
    if glow is not None: lib.set_material_instance_scalar_parameter_value(mi, "Glow", glow)
    lib.update_material_instance(mi); eal.save_asset(p, only_if_is_dirty=False)
    return mi


def mesh(N, dest, nanite):
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True); ui.set_editor_property("import_as_skeletal", False); ui.set_editor_property("import_animations", False)
    ui.set_editor_property("import_materials", False); ui.set_editor_property("import_textures", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    ui.static_mesh_import_data.set_editor_property("combine_meshes", True)
    t = unreal.AssetImportTask()
    t.filename = f"{B}/{N}/export/SM_{N}.fbx"; t.destination_path = dest; t.destination_name = f"SM_{N}"; t.automated = True; t.replace_existing = True; t.options = ui; t.save = False
    at.import_asset_tasks([t])
    sm = eal.load_asset(f"{dest}/SM_{N}")
    ns = sm.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", nanite)
    ns.set_editor_property("shape_preservation", unreal.NaniteShapePreservation.PRESERVE_AREA)
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, apply_changes=True)
    return sm


def assign(sm, choix):
    """choix(nom_de_slot, index) -> MI"""
    for i, s in enumerate(sm.static_materials):
        sm.set_material(i, choix(str(s.material_slot_name), i))


def pbr_textures(N, dest):
    e = f"{B}/{N}/export"
    return {"BaseColor": tex(f"{e}/T_{N}_BC.png", f"T_{N}_BC", dest, "BC"), "Normal": tex(f"{e}/T_{N}_N.png", f"T_{N}_N", dest, "N"),
            "ORM": tex(f"{e}/T_{N}_ORM.png", f"T_{N}_ORM", dest, "ORM")}


# ORM par defaut (AO 1, rugosite 0.7, non metal) pour la vegetation
from_path = f"{B}/_Veg_V2/T_V2_ORM_Defaut.png"
tex(from_path, "T_V2_ORM_Defaut", R, "ORM")
M = master()

veg_dir = f"{R}/Vegetation"
pal = inst("MI_Veg_Palette", veg_dir, {"BaseColor": tex(f"{B}/_Veg_V2/T_Veg_Palette.png", "T_Veg_Palette", veg_dir, "BC")}, 0.4)
barks = {}
for s, g in (("Bark", 0.5), ("BarkMort", 0.5), ("BarkPale", 0.4), ("BarkBrun", 0.5), ("BarkRacine", 0.5)):
    barks[s] = inst(f"MI_Veg_{s}", veg_dir, {"BaseColor": tex(f"{B}/_Veg_V2/T_Veg_{s}.png", f"T_Veg_{s}", veg_dir, "BC")}, g)

items = []  # (cle, chemin V1, chemin V2)
for v in VEG:
    N = f"Prop_{v}_V2"
    try:
        sm = mesh(N, veg_dir, True)
        assign(sm, lambda slot, i: pal if "Palette" in slot else barks.get(slot.replace("M_Veg_", ""), barks["Bark"]))
        eal.save_asset(f"{veg_dir}/SM_{N}", only_if_is_dirty=False)
        items.append((v, f"/Game/Art/Props/SM_Prop_{v}", f"{veg_dir}/SM_{N}"))
    except Exception as ex:
        log[N] = repr(ex)

for v in PROPS:
    N = f"Prop_{v}_V3" if v == "CharretteCassee" else f"Prop_{v}_V2"; dest = f"{R}/Props"
    try:
        sm = mesh(N, dest, True)
        mi = inst(f"MI_{N}", dest, pbr_textures(N, dest))
        assign(sm, lambda slot, i: pal if "Palette" in slot else barks["BarkRacine"] if "Racine" in slot else mi)
        eal.save_asset(f"{dest}/SM_{N}", only_if_is_dirty=False)
        items.append((v, f"/Game/Art/Props/SM_Prop_{v}", f"{dest}/SM_{N}"))
    except Exception as ex:
        log[N] = repr(ex)

for v1, N in ARMES:
    dest = f"{R}/Weapons"
    try:
        sm = mesh(N, dest, False)
        mi = inst(f"MI_{N}", dest, pbr_textures(N, dest))
        assign(sm, lambda slot, i: mi)
        eal.save_asset(f"{dest}/SM_{N}", only_if_is_dirty=False)
        old = f"/Game/Art/Weapons/Hache1H/SM_Hache1H" if v1 == "Hache1H" else f"/Game/Art/Weapons/SM_{v1}"
        items.append((v1, old, f"{dest}/SM_{N}"))
    except Exception as ex:
        log[N] = repr(ex)

# ---------- carte de comparaison
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lvl = f"{R}/L_Test_V2"
ok = les.load_level(lvl) if eal.does_asset_exist(lvl) else les.new_level(lvl)
for a in eas.get_all_level_actors(): eas.destroy_actor(a)


def spawn(cls, loc, rot=(0, 0, 0)):
    return eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))


def static(path, loc, scale=(1, 1, 1)):
    a = spawn(unreal.StaticMeshActor, loc)
    a.static_mesh_component.set_static_mesh(eal.load_asset(path)); a.set_actor_scale3d(unreal.Vector(*scale))
    return a


sol = static("/Engine/BasicShapes/Cube", (7000, 0, -50), (160, 50, 1))
sun = spawn(unreal.DirectionalLight, (0, 0, 1000), (0, -45, 60))
sun.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
sun.light_component.set_editor_property("atmosphere_sun_light", True)
spawn(unreal.SkyAtmosphere, (0, 0, 0))
sky = spawn(unreal.SkyLight, (0, 0, 500)); sky.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property("real_time_capture", True)
spawn(unreal.PlayerStart, (-500, 0, 110))

# une rangee par objet (axe X), V1 a Y<0, V2 a Y>0
x = 0.0
for nom, p1, p2 in items:
    m1 = eal.load_asset(p1) if eal.does_asset_exist(p1) else None
    m2 = eal.load_asset(p2)
    ext = m2.get_bounds().box_extent
    half = max(ext.x, ext.y, 50)
    x += half + 100
    z = ext.z if "Weapons" in p2 else 0
    if m1: static(p1, (x, -(half + 80), z))
    static(p2, (x, half + 80, z))
    t = spawn(unreal.TextRenderActor, (x, 0, 10), (0, 0, 90))
    t.text_render.set_editor_property("text", nom); t.text_render.set_editor_property("world_size", 24.0)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    x += half + 100
exec(compile(open(os.path.join(HERE, "ue_extra_v2.py"), encoding="utf-8").read(), "ue_extra_v2", "exec"))
les.save_current_level()
log["items"] = len(items); log["longueur_cm"] = round(x)
open("C:/Users/nmarc/AppData/Local/Temp/claude/import_v2.json", "w").write(json.dumps(log, indent=1))
print(json.dumps(log))
