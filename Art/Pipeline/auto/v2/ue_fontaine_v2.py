# UE : fontaine V2 -> maillages dedies + instances de M_Fontaine, puis BP donne par CIBLE (composants FountainMesh / MeshSacred). Aucun graphe modifie.
import unreal
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.MaterialEditingLibrary
D = "/Game/Art/_V2/Fontaine"; P = "/Game/Art/_V2/Props"; V = "/Game/Art/_V2/Vegetation"
M = eal.load_asset("/Game/Art/Props/M_Fontaine")


def copie(src, dst):
    return eal.load_asset(dst) if eal.does_asset_exist(dst) else eal.duplicate_asset(src, dst)


def mi(nom, side, veine, textures):
    p = f"{D}/{nom}"
    m = eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(nom, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    m.set_editor_property("parent", M)
    for k, t in textures.items(): lib.set_material_instance_texture_parameter_value(m, k, eal.load_asset(t))
    lib.set_material_instance_scalar_parameter_value(m, "Side", side)
    lib.set_material_instance_scalar_parameter_value(m, "VeinStrength", 0.8)
    lib.set_material_instance_vector_parameter_value(m, "VeinColor", unreal.LinearColor(*veine, 1))
    lib.update_material_instance(m); eal.save_asset(p, only_if_is_dirty=False)
    return m


def pbr(n): return {"BaseColor": f"{P}/T_{n}_BC", "Normal": f"{P}/T_{n}_N", "ORM": f"{P}/T_{n}_ORM"}


def plat(bc): return {"BaseColor": f"{V}/{bc}", "Normal": "/Engine/EngineMaterials/DefaultNormal", "ORM": "/Game/Art/_V2/T_V2_ORM_Defaut"}


COR, SAC = (0.22, 0.008, 0.4), (0.75, 0.2, 1.0)
VC_CRISTAUX, VC_RACINES = (0.18, 0.007, 0.33), (0.04, 0.002, 0.07)  # grandes surfaces violettes : lueur reduite
corps_c = mi("MI_Fontaine_Corrompue_V2", -1.0, COR, pbr("Prop_FontaineCorrompue_V2"))
cristaux = mi("MI_Fontaine_Cristaux_V2", -1.0, VC_CRISTAUX, plat("T_Veg_Palette"))
racines = mi("MI_Fontaine_Racines_V2", -1.0, VC_RACINES, plat("T_Veg_BarkRacine"))
corps_s = mi("MI_Fontaine_Sacree_V2", 1.0, SAC, pbr("Prop_FontaineSacree_V2"))

cor = copie(f"{P}/SM_Prop_FontaineCorrompue_V2", f"{D}/SM_Fontaine_Corrompue_V2")
sac = copie(f"{P}/SM_Prop_FontaineSacree_V2", f"{D}/SM_Fontaine_Sacree_V2")
for i, s in enumerate(cor.static_materials):
    n = str(s.material_slot_name)
    cor.set_material(i, racines if "Racine" in n else cristaux if "Palette" in n else corps_c)
sac.set_material(0, corps_s)
# collision : celle de la fontaine actuelle (gameplay inchange)
v1 = eal.load_asset("/Game/Art/Props/SM_Prop_FontaineCorrompue")
bs = cor.get_editor_property("body_setup")
bs.set_editor_property("agg_geom", v1.get_editor_property("body_setup").get_editor_property("agg_geom"))
# Nanite coupe : M_Fontaine est a decoupe, le repli Nanite s'affiche a la place
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for m in (cor, sac):
    ns = m.get_editor_property("nanite_settings"); ns.set_editor_property("enabled", False); sms.set_nanite_settings(m, ns, apply_changes=True)
for a in ("SM_Fontaine_Corrompue_V2", "SM_Fontaine_Sacree_V2"): eal.save_asset(f"{D}/{a}", only_if_is_dirty=False)

bp = eal.load_asset(CIBLE)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); bfl = unreal.SubobjectDataBlueprintFunctionLibrary
fait = {}
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = bfl.get_object(sds.k2_find_subobject_data_from_handle(h))
    n = o.get_name().replace("_GEN_VARIABLE", "") if o else ""
    if n in ("FountainMesh", "MeshSacred") and n not in fait:
        m = cor if n == "FountainMesh" else sac
        o.set_editor_property("static_mesh", m)
        o.set_editor_property("override_materials", [])
        fait[n] = m.get_name()
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_asset(CIBLE, only_if_is_dirty=False)
resultat = {"bp": CIBLE, "composants": fait, "collision": len(cor.get_editor_property("body_setup").get_editor_property("agg_geom").get_editor_property("convex_elems"))}
