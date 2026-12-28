# Lot 3 : import de la fee et du nain (skeletal + clips + textures + materiaux) dans /Game/Art/Characters/<N>.
# Les exports viennent de lot3_prep.py / lot3_rig.py (C:/AI/Blender/<N>/export).
import unreal, json

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
log = {}


def nom_de(chemin):
    return chemin.split("/")[-1].split(".")[0]


def importer(fichier, dest, options=None, nom=None):
    t = unreal.AssetImportTask()
    t.filename = fichier; t.destination_path = dest; t.automated = True; t.replace_existing = True; t.save = False
    if nom:
        t.destination_name = nom
    if options:
        t.replace_existing_settings = True; t.options = options
    at.import_asset_tasks([t])


def textures(N, src, dest):
    r = {}
    for s in ("BC", "N", "ORM"):
        importer(f"{src}/T_{N}_{s}.png", dest)
        r[s] = eal.load_asset(f"{dest}/T_{N}_{s}")
    r["N"].set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    r["N"].set_editor_property("flip_green_channel", True); r["N"].set_editor_property("srgb", False)
    r["ORM"].set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    r["ORM"].set_editor_property("srgb", False)
    return r


def instance(nom, dest, tx, deux_faces=False):
    mi = eal.load_asset(f"{dest}/{nom}") if eal.does_asset_exist(f"{dest}/{nom}") else \
        at.create_asset(nom, dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", eal.load_asset("/Game/Art/Materials/M_Master_PBR"))
    lib.set_material_instance_texture_parameter_value(mi, "BaseColor", tx["BC"])
    lib.set_material_instance_texture_parameter_value(mi, "Normal", tx["N"])
    lib.set_material_instance_texture_parameter_value(mi, "ORM", tx["ORM"])
    if deux_faces:
        o = mi.get_editor_property("base_property_overrides")
        o.set_editor_property("override_two_sided", True); o.set_editor_property("two_sided", True)
        mi.set_editor_property("base_property_overrides", o)
        lib.update_material_instance(mi)
    return mi


def materiau_ailes(dest):
    importer("C:/AI/Blender/Fee/export/T_Fee_Ailes.png", dest)
    tex = eal.load_asset(f"{dest}/T_Fee_Ailes")
    m = eal.load_asset(f"{dest}/M_Fee_AilesTrans") if eal.does_asset_exist(f"{dest}/M_Fee_AilesTrans") else \
        at.create_asset("M_Fee_AilesTrans", dest, unreal.Material, unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("used_with_skeletal_mesh", True)
    t = lib.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    t.set_editor_property("texture", tex)
    k = lib.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 250)
    k.set_editor_property("parameter_name", "Eclat"); k.set_editor_property("default_value", 1.0)
    mul = lib.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 0)
    lib.connect_material_expressions(t, "RGB", mul, "A")
    lib.connect_material_expressions(k, "", mul, "B")
    lib.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.connect_material_property(t, "A", unreal.MaterialProperty.MP_OPACITY)
    lib.recompile_material(m)
    return m


for N in ("Fee", "Nain"):
    src, dest = f"C:/AI/Blender/{N}/export", f"/Game/Art/Characters/{N}"
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True); ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_animations", True); ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False); ui.set_editor_property("create_physics_asset", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    importer(f"{src}/SK_{N}.fbx", dest, ui)
    for a in list(eal.list_assets(dest, recursive=False, include_folder=False)):
        n = nom_de(a)
        if "_A_" in n and not n.startswith("A_"):
            eal.rename_asset(a.split(".")[0], f"{dest}/A_{n.split('_A_', 1)[1]}")
    if N == "Fee":
        mats = {"M_Fee": instance("MI_Fee", dest, textures("Fee", src, dest), True), "M_Fee_Ailes": materiau_ailes(dest)}
    else:
        mats = {"M_Nain": instance("MI_Nain", dest, textures("Nain", src, dest), True),
                "M_Nain_marteau": instance("MI_Nain_marteau", dest, textures("Nain_marteau", "C:/AI/Blender/Nain_marteau/export", dest))}
    sk = eal.load_asset(f"{dest}/SK_{N}")
    slots = sk.get_editor_property("materials")
    nouveaux = []
    for s in slots:
        cle = str(s.material_slot_name)
        if cle in mats:
            s.set_editor_property("material_interface", mats[cle])
        nouveaux.append(s)
    sk.set_editor_property("materials", nouveaux)
    eal.save_directory(dest, only_if_is_dirty=False, recursive=True)
    b = sk.get_bounds()
    log[N] = {"dims_cm": [round(b.box_extent.x * 2), round(b.box_extent.y * 2), round(b.box_extent.z * 2)],
              "slots": {str(s.material_slot_name): s.material_interface.get_name() if s.material_interface else None
                        for s in sk.get_editor_property("materials")},
              "assets": sorted(nom_de(a) for a in eal.list_assets(dest, recursive=True, include_folder=False))}
    for a in eal.list_assets(dest, recursive=False, include_folder=False):
        o = eal.load_asset(a.split(".")[0])
        if isinstance(o, unreal.AnimSequence):
            log[N].setdefault("clips_s", {})[nom_de(a)] = round(o.get_editor_property("sequence_length"), 2)
print(json.dumps(log))
