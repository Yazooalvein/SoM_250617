# Suite de ue_import_v2.py : sols anti-repetition (/Game/Art/_V2/Sols) et heros candidat (/Game/Art/_V2/Hero)
sols_dir = f"{R}/Sols"; S = f"{B}/_Sols_V2"
T = {n: tex(f"{S}/{n}_BC.png", f"T_{n}_BC", sols_dir, "BC") for n in ("Herbe", "Terre", "Pierre", "HerbeMana", "PierreMana")}
CODE = """struct F {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
    return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + 1), f.x), f.y); }
} f;
float2 p = WP.xy;
float2 uv = p / Tile;
float2 uv2 = float2(uv.x * 0.8 - uv.y * 0.6, uv.x * 0.6 + uv.y * 0.8) * 0.73 + 0.37;
float w = smoothstep(0.35, 0.65, f.n(p / 450));
float3 a = lerp(Tex.Sample(TexSampler, uv).rgb, Tex.Sample(TexSampler, uv2).rgb, w);
float3 b = lerp(TexMana.Sample(TexManaSampler, uv).rgb, TexMana.Sample(TexManaSampler, uv2).rgb, w);
float m = smoothstep(1 - Mana, 1.12 - Mana, f.n(p / 900 + 17) * 0.7 + f.n(p / 250) * 0.3);
return lerp(a, b, m) * (0.88 + 0.24 * f.n(p / 1600 + 5));"""


def master_sol():
    p = f"{sols_dir}/M_V2_Sol"
    if eal.does_asset_exist(p): return eal.load_asset(p)
    m = at.create_asset("M_V2_Sol", sols_dir, unreal.Material, unreal.MaterialFactoryNew())

    def node(cls, y, nom=None, **props):
        e = lib.create_material_expression(m, cls, -800, y)
        if nom: e.set_editor_property("parameter_name", nom)
        for k, v in props.items(): e.set_editor_property(k, v)
        return e
    ins = {"WP": node(unreal.MaterialExpressionWorldPosition, -300),
           "Tex": node(unreal.MaterialExpressionTextureObjectParameter, -150, "Tex", texture=T["Herbe"]),
           "TexMana": node(unreal.MaterialExpressionTextureObjectParameter, 50, "TexMana", texture=T["HerbeMana"]),
           "Tile": node(unreal.MaterialExpressionScalarParameter, 250, "Tile", default_value=400.0),
           "Mana": node(unreal.MaterialExpressionScalarParameter, 350, "Mana", default_value=0.35)}
    c = lib.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 0)
    c.set_editor_property("code", CODE); c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ci = []
    for nom in ins:
        x = unreal.CustomInput(); x.set_editor_property("input_name", nom); ci.append(x)
    c.set_editor_property("inputs", ci)
    for nom, e in ins.items(): lib.connect_material_expressions(e, "", c, nom)
    rough = lib.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 300); rough.set_editor_property("r", 0.9)
    lib.connect_material_property(c, "", MP.MP_BASE_COLOR); lib.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    lib.recompile_material(m); eal.save_asset(p, only_if_is_dirty=False)
    return m


try:
    ms = master_sol()
    for i, (nom, a, b, mana) in enumerate((("Herbe", "Herbe", "HerbeMana", 0.35), ("Terre", "Terre", "Terre", 0.0), ("Pierre", "Pierre", "PierreMana", 0.35))):
        p = f"{sols_dir}/MI_Sol_{nom}"
        mi = eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(f"MI_Sol_{nom}", sols_dir, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", ms)
        lib.set_material_instance_texture_parameter_value(mi, "Tex", T[a]); lib.set_material_instance_texture_parameter_value(mi, "TexMana", T[b])
        lib.set_material_instance_scalar_parameter_value(mi, "Mana", mana); lib.update_material_instance(mi); eal.save_asset(p, only_if_is_dirty=False)
        a2 = static("/Engine/BasicShapes/Plane", (800 + i * 2100, -3600, 1), (20, 20, 1)); a2.static_mesh_component.set_material(0, mi); a2.set_actor_label(f"Sol_{nom}")
    log["sols"] = 3
except Exception as ex:
    log["sols"] = repr(ex)

try:
    hd = f"{R}/Hero"; E = f"{B}/_Hero_V2/export"
    ui = unreal.FbxImportUI()
    for k, v in (("import_mesh", True), ("import_as_skeletal", False), ("import_animations", False), ("import_materials", False), ("import_textures", False),
                 ("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)):
        ui.set_editor_property(k, v)
    ui.static_mesh_import_data.set_editor_property("combine_meshes", True)
    t = unreal.AssetImportTask()
    t.filename = f"{E}/SM_Hero2_Proto.fbx"; t.destination_path = hd; t.destination_name = "SM_Hero2_Proto"; t.automated = True; t.replace_existing = True; t.options = ui; t.save = False
    at.import_asset_tasks([t])
    sm = eal.load_asset(f"{hd}/SM_Hero2_Proto")
    mis = {n: inst(f"MI_Hero2_{n}", hd, {"BaseColor": tex(f"{E}/T_Hero2_{n}.png", f"T_Hero2_{n}", hd, "BC")}, 0.0) for n in ("Corps", "Tete", "VetFace", "VetDos")}
    assign(sm, lambda slot, i: mis["Tete" if "Tete" in slot else "VetFace" if "Face" in slot else "VetDos" if "Dos" in slot else "Corps"])
    eal.save_asset(f"{hd}/SM_Hero2_Proto", only_if_is_dirty=False)
    a = static(f"{hd}/SM_Hero2_Proto", (-150, 150, 0)); a.set_actor_rotation(unreal.Rotator(yaw=90), False); a.set_actor_label("Hero2_Proto")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    old = [str(d.package_name) for d in reg.get_assets_by_path("/Game", recursive=True) if str(d.asset_name) == "SK_Hero"]
    if old:
        b = spawn(unreal.SkeletalMeshActor, (-150, -150, 0), (0, 0, 90)); b.skeletal_mesh_component.set_skinned_asset_and_update(eal.load_asset(old[0])); b.set_actor_label("Hero_V1")
    log["hero"] = {"slots": [str(x.material_slot_name) for x in sm.static_materials], "taille_cm": round(sm.get_bounds().box_extent.z * 2), "v1": old}
except Exception as ex:
    log["hero"] = repr(ex)
