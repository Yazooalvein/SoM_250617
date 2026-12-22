# UE (execute_python) : matieres de transition et d'effets de la fontaine, import des meshes d'effets, composants du BP_Fountain_Actor.
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
DOSSIER = "/Game/Art/Props"
MP = unreal.MaterialProperty


def materiau(nom):
    p = f"{DOSSIER}/{nom}"
    m = eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(nom, DOSSIER, unreal.Material, unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(m)
    return m


def noeud(m, cls, x, y, **props):
    n = lib.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def scalaire(m, nom, v, y):
    return noeud(m, unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=nom, default_value=v)


def couleur(m, nom, rgb, y):
    return noeud(m, unreal.MaterialExpressionVectorParameter, -900, y, parameter_name=nom, default_value=unreal.LinearColor(*rgb, 1))


def hlsl(m, code, entrees, sortie, y):
    n = noeud(m, unreal.MaterialExpressionCustom, -350, y, code=code, output_type=sortie)
    ins = []
    for nom, _, _ in entrees:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nom)
        ins.append(ci)
    n.set_editor_property("inputs", ins)
    for nom, src, pin in entrees:
        assert lib.connect_material_expressions(src, pin, n, nom), nom
    return n


T1, T3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3
# hauteur (cm) au-dessus du pied de la fontaine, bruitee, moins la hauteur du front
FRONT = ("float3 q = WP * 0.07; float3 i = floor(q); float3 f = frac(q); f = f*f*(3-2*f);\n"
         "#define H(o) frac(sin(dot(i+o, float3(127.1,311.7,74.7)))*43758.5453)\n"
         "float n = lerp(lerp(lerp(H(float3(0,0,0)),H(float3(1,0,0)),f.x), lerp(H(float3(0,1,0)),H(float3(1,1,0)),f.x), f.y),\n"
         "               lerp(lerp(H(float3(0,0,1)),H(float3(1,0,1)),f.x), lerp(H(float3(0,1,1)),H(float3(1,1,1)),f.x), f.y), f.z);\n"
         "#undef H\n"
         "float d = WP.z - AP.z + (n - 0.5) * 16 - Front;\n")

m = materiau("M_Fontaine")
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
m.set_editor_property("two_sided", True)
tex = {}
for i, (nom, st) in enumerate((("BaseColor", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR), ("Normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), ("ORM", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))):
    t = noeud(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, -500 + 220 * i, parameter_name=nom)
    t.set_editor_property("texture", eal.load_asset(f"{DOSSIER}/T_Prop_FontaineCorrompue_{ {'BaseColor': 'BC', 'Normal': 'N', 'ORM': 'ORM'}[nom]}"))
    t.set_editor_property("sampler_type", st)
    tex[nom] = t
wp = noeud(m, unreal.MaterialExpressionWorldPosition, -900, 200)
ap = noeud(m, unreal.MaterialExpressionActorPositionWS, -900, 280)
front = scalaire(m, "Front", -40.0, 360)
side = scalaire(m, "Side", -1.0, 440)
vs = scalaire(m, "VeinStrength", 0.8, 520)
vc = couleur(m, "VeinColor", (0.55, 0.02, 1.0), 600)
ec = couleur(m, "EdgeColor", (1.0, 0.42, 0.03), 780)
es = scalaire(m, "EdgeStrength", 8.0, 960)
base = [("WP", wp, ""), ("AP", ap, ""), ("Front", front, "")]
masque = hlsl(m, FRONT + "return saturate(-d * Side * 1000);", base + [("Side", side, "")], T1, 200)
emis = hlsl(m, FRONT + "float v = saturate((min(BC.r, BC.b) - BC.g - 0.03) * 14);\n"
               "float e = saturate(1 - abs(d) / 3.0);\n"
               "return v * VS * VC + e * ES * EC;",
            base + [("BC", tex["BaseColor"], "RGB"), ("VS", vs, ""), ("VC", vc, ""), ("ES", es, ""), ("EC", ec, "")], T3, 500)
lib.connect_material_property(tex["BaseColor"], "RGB", MP.MP_BASE_COLOR)
lib.connect_material_property(tex["Normal"], "RGB", MP.MP_NORMAL)
lib.connect_material_property(tex["ORM"], "R", MP.MP_AMBIENT_OCCLUSION)
lib.connect_material_property(tex["ORM"], "G", MP.MP_ROUGHNESS)
lib.connect_material_property(tex["ORM"], "B", MP.MP_METALLIC)
lib.connect_material_property(masque, "", MP.MP_OPACITY_MASK)
lib.connect_material_property(emis, "", MP.MP_EMISSIVE_COLOR)
lib.recompile_material(m)

# les MI importees passent sous M_Fontaine (memes noms de textures)
for n, side_v, vein, vcol in (("Prop_FontaineCorrompue", -1.0, 0.8, (0.55, 0.02, 1.0)), ("Prop_FontaineSacree", 1.0, 0.8, (0.75, 0.2, 1.0))):
    mi = eal.load_asset(f"{DOSSIER}/MI_{n}")
    mi.set_editor_property("parent", m)
    lib.set_material_instance_scalar_parameter_value(mi, "Side", side_v)
    lib.set_material_instance_scalar_parameter_value(mi, "VeinStrength", vein)
    lib.set_material_instance_vector_parameter_value(mi, "VeinColor", unreal.LinearColor(*vcol, 1))
    lib.update_material_instance(mi)

# eau (nappe et jets) et eclats : non eclaires, pilotes par Flow / Glow
w = materiau("M_FontaineEau")
w.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
w.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
w.set_editor_property("two_sided", True)
uv = noeud(w, unreal.MaterialExpressionTextureCoordinate, -900, 0)
tm = noeud(w, unreal.MaterialExpressionTime, -900, 100)
flow = scalaire(w, "Flow", 0.0, 200)
col = couleur(w, "Color", (0.35, 0.75, 1.0), 300)
e = [("UV", uv, ""), ("T", tm, ""), ("Flow", flow, "")]
op = hlsl(w, "float s = 0.5 + 0.5 * sin((UV.x * 9 - T * 2.2) * 6.2831 + sin(UV.y * 12.566) * 1.5);\n"
             "return saturate((Flow * 1.05 - UV.x) * 20) * (0.35 + 0.3 * s);", e, T1, 0)
rgb = hlsl(w, "float s = 0.5 + 0.5 * sin((UV.x * 9 - T * 2.2) * 6.2831 + sin(UV.y * 12.566) * 1.5);\n"
              "return C * (0.7 + 0.9 * s * s);", [("UV", uv, ""), ("T", tm, ""), ("C", col, "")], T3, 250)
lib.connect_material_property(rgb, "", MP.MP_EMISSIVE_COLOR)
lib.connect_material_property(op, "", MP.MP_OPACITY)
lib.recompile_material(w)

s = materiau("M_FontaineEclats")
s.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
s.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
uv = noeud(s, unreal.MaterialExpressionTextureCoordinate, -900, 0)
tm = noeud(s, unreal.MaterialExpressionTime, -900, 100)
glow = scalaire(s, "Glow", 0.0, 200)
col = couleur(s, "Color", (1.0, 0.6, 0.15), 300)
e = [("UV", uv, ""), ("T", tm, "")]
em = hlsl(s, "float p = frac(T * 0.22 + UV.x); return C * Glow * 10 * sin(p * 3.14159);", e + [("Glow", glow, ""), ("C", col, "")], T3, 0)
wpo = hlsl(s, "float p = frac(T * 0.22 + UV.x); return float3(0, 0, p * 55);", e, T3, 250)
lib.connect_material_property(em, "", MP.MP_EMISSIVE_COLOR)
lib.connect_material_property(wpo, "", MP.MP_WORLD_POSITION_OFFSET)
lib.recompile_material(s)

# meshes d'effets
for n, mat in (("SM_FontaineJets", w), ("SM_FontaineEclats", s)):
    ui = unreal.FbxImportUI()
    for k, v in (("import_mesh", True), ("import_as_skeletal", False), ("import_animations", False), ("import_materials", False), ("import_textures", False), ("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)):
        ui.set_editor_property(k, v)
    t = unreal.AssetImportTask()
    t.filename = f"C:/AI/Blender/Fontaine_FX/{n}.fbx"; t.destination_path = DOSSIER
    t.automated = True; t.replace_existing = True; t.save = False; t.options = ui
    at.import_asset_tasks([t])
    sm = eal.load_asset(f"{DOSSIER}/{n}")
    sm.set_material(0, mat)

# collision simple sur la fontaine corrompue (porte la collision des deux etats)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
cor = eal.load_asset(f"{DOSSIER}/SM_Prop_FontaineCorrompue")
sms.remove_collisions(cor)
sms.add_simple_collisions(cor, unreal.ScriptCollisionShapeType.NDOP10_Z)

for n in ("M_Fontaine", "M_FontaineEau", "M_FontaineEclats", "MI_Prop_FontaineCorrompue", "MI_Prop_FontaineSacree", "SM_FontaineJets", "SM_FontaineEclats", "SM_Prop_FontaineCorrompue"):
    eal.save_asset(f"{DOSSIER}/{n}", only_if_is_dirty=False)

# composants du BP
bp = eal.load_asset("/Game/Systems/Save/BP_Fountain_Actor")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
bfl = unreal.SubobjectDataBlueprintFunctionLibrary


def composants():
    d = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        data = bfl.get_data(h)
        o = bfl.get_object(data)
        if o:
            d[o.get_name().replace("_GEN_VARIABLE", "")] = (h, o)
    return d


def ajoute(nom):
    c = composants()
    if nom not in c:
        params = unreal.AddNewSubobjectParams(parent_handle=c["DefaultSceneRoot"][0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        h, raison = sds.add_new_subobject(params)
        sds.rename_subobject(h, unreal.Text(nom))
    return composants()[nom][1]


def regle(o, mesh, loc=(0, 0, 0), scale=(1, 1, 1), visible=True, collision=False, mat=None):
    o.set_editor_property("static_mesh", eal.load_asset(mesh))
    o.set_editor_property("relative_location", unreal.Vector(*loc))
    o.set_editor_property("relative_scale3d", unreal.Vector(*scale))
    o.set_editor_property("visible", visible)
    o.set_collision_profile_name("BlockAll" if collision else "NoCollision")
    if mat:
        o.set_material(0, eal.load_asset(mat))


regle(composants()["FountainMesh"][1], f"{DOSSIER}/SM_Prop_FontaineCorrompue", collision=True)
regle(ajoute("MeshSacred"), f"{DOSSIER}/SM_Prop_FontaineSacree", visible=False)
regle(ajoute("WaterPool"), "/Engine/BasicShapes/Cylinder", loc=(0, 0, 83), scale=(0.66, 0.66, 0.01), visible=False, mat=f"{DOSSIER}/M_FontaineEau")
regle(ajoute("WaterJets"), f"{DOSSIER}/SM_FontaineJets", visible=False)
regle(ajoute("Sparkles"), f"{DOSSIER}/SM_FontaineEclats", visible=False)
light = composants()["PointLight"][1]
light.set_editor_property("relative_location", unreal.Vector(0, 0, 200))
light.set_editor_property("intensity", 500.0)
light.set_editor_property("light_color", unreal.Color(r=188, g=89, b=255, a=255))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_asset("/Game/Systems/Save/BP_Fountain_Actor", only_if_is_dirty=False)
resultat = {n: o.get_class().get_name() for n, (h, o) in composants().items()}
