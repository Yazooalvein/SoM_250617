import unreal
D = "/Game/Art/Characters/Hero_Tenue4"
t = unreal.AssetImportTask()
t.filename = "C:/AI/Blender/Hero_corps/v4/export/T_Hero_Tenue4_Traits_ORM.png"
t.destination_path = D
t.destination_name = "T_Hero_Tenue4_Traits_ORM"
t.automated = True
t.replace_existing = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
orm = unreal.load_asset(D + "/T_Hero_Tenue4_Traits_ORM")
orm.set_editor_property("srgb", False)
orm.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
mi = unreal.load_asset(D + "/MI_Hero_Tenue4_Traits")
unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mi, "ORM", orm)
unreal.EditorAssetLibrary.save_loaded_asset(orm)
unreal.EditorAssetLibrary.save_loaded_asset(mi)
for n in ("BaseColor", "Normal", "ORM"):
    print(n, unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mi, n).get_name())
