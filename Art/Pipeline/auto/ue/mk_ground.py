# Sols C2 : importe 4 textures seamless (night/ground), cree M_Ground_Tile (UV alignees monde, TileSize en cm) + 4 instances MI_Ground_*.
# Idempotent. Resultat dans la variable `log`.
import unreal
HERE = 'C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Pipeline/auto/night/ground'
DEST = '/Game/Art/Ground'
SOLS = {'Herbe': 400.0, 'HerbeFleurie': 400.0, 'TerreChemin': 300.0, 'Pierre': 300.0}
eal = unreal.EditorAssetLibrary; lib = unreal.MaterialEditingLibrary; at = unreal.AssetToolsHelpers.get_asset_tools()
log = {}
if not eal.does_directory_exist(DEST): eal.make_directory(DEST)
for n in SOLS:
    p = f'{DEST}/T_Ground_{n}'
    if not eal.does_asset_exist(p):
        t = unreal.AssetImportTask(); t.filename = f'{HERE}/{n}_c0.png'; t.destination_path = DEST; t.destination_name = f'T_Ground_{n}'
        t.automated = True; t.replace_existing = True; t.save = True
        at.import_asset_tasks([t])
mp = f'{DEST}/M_Ground_Tile'
if not eal.does_asset_exist(mp):
    m = at.create_asset('M_Ground_Tile', DEST, unreal.Material, unreal.MaterialFactoryNew())
    wp = lib.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 0)
    mask = lib.create_material_expression(m, unreal.MaterialExpressionComponentMask, -700, 0)
    mask.set_editor_property('r', True); mask.set_editor_property('g', True); mask.set_editor_property('b', False); mask.set_editor_property('a', False)
    size = lib.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 200)
    size.set_editor_property('parameter_name', 'TileSize'); size.set_editor_property('default_value', 400.0)
    div = lib.create_material_expression(m, unreal.MaterialExpressionDivide, -500, 0)
    tex = lib.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -250, 0)
    tex.set_editor_property('parameter_name', 'Color')
    tint = lib.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -250, 250)
    tint.set_editor_property('parameter_name', 'Tint'); tint.set_editor_property('default_value', unreal.LinearColor(1, 1, 1, 1))
    mul = lib.create_material_expression(m, unreal.MaterialExpressionMultiply, 50, 0)
    rough = lib.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -250, 450)
    rough.set_editor_property('parameter_name', 'Roughness'); rough.set_editor_property('default_value', 0.9)
    lib.connect_material_expressions(wp, '', mask, '')
    lib.connect_material_expressions(mask, '', div, 'A'); lib.connect_material_expressions(size, '', div, 'B')
    lib.connect_material_expressions(div, '', tex, 'UVs')
    lib.connect_material_expressions(tex, 'RGB', mul, 'A'); lib.connect_material_expressions(tint, '', mul, 'B')
    lib.connect_material_property(mul, '', unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(m); eal.save_loaded_asset(m)
m = eal.load_asset(mp)
for n, size in SOLS.items():
    ip = f'{DEST}/MI_Ground_{n}'
    mi = eal.load_asset(ip) if eal.does_asset_exist(ip) else at.create_asset(f'MI_Ground_{n}', DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', m)
    lib.set_material_instance_texture_parameter_value(mi, 'Color', eal.load_asset(f'{DEST}/T_Ground_{n}'))
    lib.set_material_instance_scalar_parameter_value(mi, 'TileSize', size)
    lib.update_material_instance(mi); eal.save_loaded_asset(mi)
    log[n] = 'ok'
