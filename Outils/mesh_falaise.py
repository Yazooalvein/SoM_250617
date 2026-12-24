"""MAP-Mountain -- prop de falaise provisoire : /Game/Art/Greybox/SM_Greybox_Falaise_A/B + materiau triplanaire.

Editeur : execute_python avec  exec(open(<ce fichier>, encoding='utf-8').read())
10 x 5 x 12 m (X = longueur), origine au pied, sans collision propre (decor).
"""
import unreal

DIR = '/Game/Art/Greybox'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

# ---------------------------------------------------------------- materiau : projection sur 3 axes + strates
mat_path = DIR + '/M_Greybox_Falaise'
mat = unreal.load_asset(mat_path) if EAL.does_asset_exist(mat_path) else \
    unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Greybox_Falaise', DIR, unreal.Material,
                                                            unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(mat)
tex = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureObject, -600, 0)
tex.set_editor_property('texture', unreal.load_asset('/Game/Art/Ground/T_Ground_Pierre'))
pos = MEL.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -600, 200)
nor = MEL.create_material_expression(mat, unreal.MaterialExpressionVertexNormalWS, -600, 300)
cus = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, -300, 0)
inputs = []
for n in ('Tex', 'P', 'N'):
    i = unreal.CustomInput()
    i.set_editor_property('input_name', n)
    inputs.append(i)
cus.set_editor_property('inputs', inputs)
cus.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
cus.set_editor_property('code', """
float3 w = pow(abs(N), 4); w /= dot(w, 1);
float3 p = P / 700.0;
float3 c = Texture2DSample(Tex, TexSampler, p.yz).rgb * w.x
         + Texture2DSample(Tex, TexSampler, p.xz).rgb * w.y
         + Texture2DSample(Tex, TexSampler, p.xy).rgb * w.z;
float z = P.z + 60.0 * sin(P.x / 310.0) + 45.0 * sin(P.y / 230.0);
float strate = 0.75 + 0.25 * sin(z / 95.0) * sin(z / 41.0);
return c * strate * float3(0.55, 0.47, 0.40);
""")
for src, name in ((tex, 'Tex'), (pos, 'P'), (nor, 'N')):
    MEL.connect_material_expressions(src, '', cus, name)
MEL.connect_material_property(cus, '', unreal.MaterialProperty.MP_BASE_COLOR)
rough = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 300)
rough.set_editor_property('r', 0.95)
MEL.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
MEL.recompile_material(mat)
EAL.save_loaded_asset(mat)

# ---------------------------------------------------------------- meshes
OUT = []
for suffix, seed in (('A', 7), ('B', 23)):
    path = DIR + '/SM_Greybox_Falaise_' + suffix
    if EAL.does_asset_exist(path):
        OUT.append(path)
        continue
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_Primitives.append_box(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(),
                                                1000, 500, 1200, 10, 5, 12, unreal.GeometryScriptPrimitiveOriginMode.BASE)
    for freq, mag, s in ((0.0035, 130.0, seed), (0.012, 45.0, seed + 1)):
        layer = unreal.GeometryScriptPerlinNoiseLayerOptions()
        layer.set_editor_property('frequency', freq)
        layer.set_editor_property('magnitude', mag)
        layer.set_editor_property('random_seed', s)
        opt = unreal.GeometryScriptPerlinNoiseOptions()
        opt.set_editor_property('base_layer', layer)
        opt.set_editor_property('apply_along_normal', False)
        unreal.GeometryScript_MeshDeformers.apply_perlin_noise_to_mesh2(dm, unreal.GeometryScriptMeshSelection(), opt)
    unreal.GeometryScript_Normals.set_per_face_normals(dm)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
        dm, path, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    sm = res[0] if isinstance(res, tuple) else res
    sm.set_material(0, mat)
    EAL.save_loaded_asset(sm)
    OUT.append(path)
RESULT = OUT
