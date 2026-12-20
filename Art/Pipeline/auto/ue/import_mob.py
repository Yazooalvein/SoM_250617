import unreal, json
N = NAME
src = f"C:/AI/Blender/{N}/export"
dest = globals().get("DEST", f"/Game/Art/Mobs/{N}")
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
log = {}
try:
    if eal.does_directory_exist(dest):
        eal.delete_directory(dest)
    def imp_tex(suffix):
        t = unreal.AssetImportTask()
        t.filename = f"{src}/T_{N}_{suffix}.png"; t.destination_path = dest; t.automated = True; t.replace_existing = True; t.save = False
        at.import_asset_tasks([t])
        return eal.load_asset(f"{dest}/T_{N}_{suffix}")
    bc, nm, orm = imp_tex("BC"), imp_tex("N"), imp_tex("ORM")
    nm.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); nm.set_editor_property("flip_green_channel", True); nm.set_editor_property("srgb", False)
    orm.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); orm.set_editor_property("srgb", False)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True); ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_animations", True); ui.set_editor_property("import_materials", True); ui.set_editor_property("import_textures", False)
    ui.set_editor_property("create_physics_asset", False)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    t = unreal.AssetImportTask()
    t.filename = f"{src}/SK_{N}.fbx"; t.destination_path = dest; t.automated = True; t.replace_existing = True; t.replace_existing_settings = True; t.save = False; t.options = ui
    at.import_asset_tasks([t])
    # clips : SK_<Armature>_A_X -> A_X
    for a in list(eal.list_assets(dest, recursive=False, include_folder=False)):
        name = a.split("/")[-1].split(".")[0]
        if "_A_" in name and not name.startswith("A_"):
            new = "A_" + name.split("_A_", 1)[1]
            eal.rename_asset(a.split(".")[0], f"{dest}/{new}")
    # materiau
    mi = at.create_asset(f"MI_{N}", dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", eal.load_asset("/Game/Art/Materials/M_Master_PBR"))
    lib = unreal.MaterialEditingLibrary
    lib.set_material_instance_texture_parameter_value(mi, "BaseColor", bc)
    lib.set_material_instance_texture_parameter_value(mi, "Normal", nm)
    lib.set_material_instance_texture_parameter_value(mi, "ORM", orm)
    for a in list(eal.list_assets(dest, recursive=False, include_folder=False)):
        name = a.split("/")[-1].split(".")[0]
        if name == f"M_{N}" or (name.startswith("M_") and "Master" not in name):
            eal.delete_asset(a.split(".")[0])
    eal.save_directory(dest, only_if_is_dirty=False, recursive=True)
    sk = eal.load_asset(f"{dest}/SK_{N}")
    b = sk.get_bounds()
    log["bounds"] = [round(b.box_extent.x*2), round(b.box_extent.y*2), round(b.box_extent.z*2)]
    log["slots"] = [str(m.material_slot_name) for m in sk.get_editor_property("materials")]
    log["assets"] = [a.split("/")[-1].split(".")[0] for a in eal.list_assets(dest, recursive=True, include_folder=False)]
except Exception as e:
    log["error"] = repr(e)
open(f"C:/Users/nmarc/AppData/Local/Temp/claude/import_{N}.json", "w").write(json.dumps(log))
