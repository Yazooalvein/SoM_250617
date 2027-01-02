"""Importe Hero_Tenue4 dans un dossier a part. Ne touche ni a SK_Hero, ni a Tenue3, ni aux Blueprints."""
import unreal

SRC = "C:/AI/Blender/Hero_corps/v4/export/"
DST = "/Game/Art/Characters/Hero_Tenue4"
T3 = "/Game/Art/Characters/Hero_Tenue3"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
old_mesh = unreal.load_asset(T3 + "/SK_Hero_Tenue3")
skeleton = old_mesh.get_editor_property("skeleton")
assert not eal.does_asset_exist(DST + "/SK_Hero_Tenue4"), "SK_Hero_Tenue4 existe deja"


def task(file, name, options=None):
    t = unreal.AssetImportTask()
    t.filename = SRC + file
    t.destination_path = DST
    t.destination_name = name
    t.automated = True
    t.save = False
    t.replace_existing = True
    if options:
        t.options = options
    tools.import_asset_tasks([t])
    return unreal.load_asset(DST + "/" + name)


unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
o = unreal.FbxImportUI()
o.import_mesh = True
o.import_as_skeletal = True
o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
o.skeleton = skeleton
o.import_animations = False
o.import_materials = False
o.import_textures = False
o.create_physics_asset = False
mesh = task("SK_Hero_Tenue4.fbx", "SK_Hero_Tenue4", o)

bc = task("T_Hero_Tenue4_BC.png", "T_Hero_Tenue4_BC")
pal = task("T_Hero_Tenue4_Traits.png", "T_Hero_Tenue4_Traits")
pal.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
pal.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)

# materiau du corps : copie de celui de la Tenue 3, avec la texture nettoyee
old_mi = old_mesh.get_editor_property("materials")[0].get_editor_property("material_interface")
old_bc = unreal.load_asset(T3 + "/T_Hero_Tenue3_BC")
mel = unreal.MaterialEditingLibrary


def dup(name):
    assert eal.duplicate_asset(old_mi.get_path_name(), DST + "/" + name)
    return unreal.load_asset(DST + "/" + name)


mi = dup("MI_Hero_Tenue4")
names = [str(n) for n in mel.get_texture_parameter_names(mi)]
bc_params = [n for n in names if mel.get_material_instance_texture_parameter_value(mi, n) == old_bc]
print("parametres", names, "couleur", bc_params)
assert bc_params
for n in bc_params:
    mel.set_material_instance_texture_parameter_value(mi, n, bc)

# materiau des traits : memes reglages, palette en couleur, ni relief ni metal
tr = dup("MI_Hero_Tenue4_Traits")
for n in names:
    low = n.lower()
    if n in bc_params:
        mel.set_material_instance_texture_parameter_value(tr, n, pal)
    elif "norm" in low or low == "n":
        mel.set_material_instance_texture_parameter_value(tr, n, unreal.load_asset("/Engine/EngineMaterials/DefaultNormal"))
    elif "orm" in low:
        mel.set_material_instance_texture_parameter_value(tr, n, unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
print("scalaires", [str(n) for n in mel.get_scalar_parameter_names(tr)])

mats = mesh.get_editor_property("materials")
slots = [str(m.get_editor_property("material_slot_name")) for m in mats]
print("emplacements", slots)
sk = unreal.SkeletalMeshToolset if hasattr(unreal, "SkeletalMeshToolset") else None
new = []
for m in mats:
    slot = str(m.get_editor_property("material_slot_name"))
    m.set_editor_property("material_interface", tr if "traits" in slot.lower() else mi)
    new.append(m)
mesh.set_editor_property("materials", new)
for a in (mesh, bc, pal, mi, tr):
    eal.save_loaded_asset(a)
for m in mesh.get_editor_property("materials"):
    print(m.get_editor_property("material_slot_name"), m.get_editor_property("material_interface").get_name())
print("squelette", mesh.get_editor_property("skeleton").get_path_name())
