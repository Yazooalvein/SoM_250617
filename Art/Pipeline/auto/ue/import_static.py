import unreal, json
# Import de meshes STATIQUES (props / armes) depuis C:/AI/Blender/<N>/export (SM_<N>.fbx + T_<N>_BC/N/ORM.png). A lancer via execute_python avec NAMES = [...] (liste de noms).
# Destination : /Game/Art/Props (Prop_*) ou /Game/Art/Weapons (Arme_*), dossier plat. Materiau : MI_<N> (parent M_Master_PBR) assigne avec set_material.
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
log = {}
for N in NAMES:
    src = f"C:/AI/Blender/{N}/export"
    dest = "/Game/Art/Weapons" if N.startswith("Arme_") else "/Game/Art/Props"
    try:
        for suffix in ("BC", "N", "ORM", ):
            if eal.does_asset_exist(f"{dest}/T_{N}_{suffix}"): eal.delete_asset(f"{dest}/T_{N}_{suffix}")
        for old in (f"{dest}/SM_{N}", f"{dest}/MI_{N}"):
            if eal.does_asset_exist(old): eal.delete_asset(old)
        def imp_tex(suffix):
            t = unreal.AssetImportTask()
            t.filename = f"{src}/T_{N}_{suffix}.png"; t.destination_path = dest; t.automated = True; t.replace_existing = True; t.save = False
            at.import_asset_tasks([t])
            return eal.load_asset(f"{dest}/T_{N}_{suffix}")
        bc, nm, orm = imp_tex("BC"), imp_tex("N"), imp_tex("ORM")
        nm.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); nm.set_editor_property("flip_green_channel", True); nm.set_editor_property("srgb", False)
        orm.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS); orm.set_editor_property("srgb", False)
        ui = unreal.FbxImportUI()
        ui.set_editor_property("import_mesh", True); ui.set_editor_property("import_as_skeletal", False); ui.set_editor_property("import_animations", False)
        ui.set_editor_property("import_materials", True); ui.set_editor_property("import_textures", False)
        ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
        t = unreal.AssetImportTask()
        t.filename = f"{src}/SM_{N}.fbx"; t.destination_path = dest; t.automated = True; t.replace_existing = True; t.replace_existing_settings = True; t.save = False; t.options = ui
        at.import_asset_tasks([t])
        mi = at.create_asset(f"MI_{N}", dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", eal.load_asset("/Game/Art/Materials/M_Master_PBR"))
        lib.set_material_instance_texture_parameter_value(mi, "BaseColor", bc)
        lib.set_material_instance_texture_parameter_value(mi, "Normal", nm)
        lib.set_material_instance_texture_parameter_value(mi, "ORM", orm)
        for a in list(eal.list_assets(dest, recursive=False, include_folder=False)):           # materiaux auto-crees par l'import FBX
            name = a.split("/")[-1].split(".")[0]
            if name == f"M_{N}" or name == f"SK_{N}" or (name.startswith("M_") and "Master" not in name and N in name):
                eal.delete_asset(a.split(".")[0])
        sm = eal.load_asset(f"{dest}/SM_{N}")
        sm.set_material(0, mi)
        eal.save_asset(f"{dest}/SM_{N}", only_if_is_dirty=False)
        eal.save_asset(f"{dest}/MI_{N}", only_if_is_dirty=False)
        for s in ("BC", "N", "ORM"): eal.save_asset(f"{dest}/T_{N}_{s}", only_if_is_dirty=False)
        b = sm.get_bounds()
        log[N] = {"bounds_cm": [round(b.box_extent.x * 2), round(b.box_extent.y * 2), round(b.box_extent.z * 2)], "tris": sm.get_num_triangles(0) if hasattr(sm, "get_num_triangles") else None}
    except Exception as e:
        log[N] = {"error": repr(e)}
open("C:/Users/nmarc/AppData/Local/Temp/claude/import_static.json", "w").write(json.dumps(log))
