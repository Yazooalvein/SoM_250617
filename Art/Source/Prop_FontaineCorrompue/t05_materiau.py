# Prop_FontaineCorrompue T02 etape 5 -- materiau PBR M_Prop_FontaineCorrompue sur le low, branche sur les textures bakees
#   T_Prop_FontaineCorrompue_BC (sRGB) -> Base Color ; T_Prop_FontaineCorrompue_ORM (Non-Color : R=AO, G=rugosite, B=metal) ; T_Prop_FontaineCorrompue_N (Non-Color, OpenGL +Y)
#   Le high SK_Prop_FontaineCorrompue_high est garde dans le .blend (source de re-bake) mais masque au rendu et exclu de l'export.
# Usage : run_in_blender.py --blend SK_Prop_FontaineCorrompue_T10_04_baked.blend t10_05_materiau.py -- <blend_sortie> <dossier_textures>
import bpy, json, os, sys

out, tex = sys.argv[sys.argv.index("--") + 1:][:2]
lo = bpy.data.objects["SK_Prop_FontaineCorrompue"]
hi = bpy.data.objects["SK_Prop_FontaineCorrompue_high"]
hi.hide_render = True
hi.hide_set(True)

mat = bpy.data.materials.get("M_Prop_FontaineCorrompue") or bpy.data.materials.new("M_Prop_FontaineCorrompue")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
outn = nt.nodes.new("ShaderNodeOutputMaterial"); outn.location = (600, 0)
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
nt.links.new(bsdf.outputs["BSDF"], outn.inputs["Surface"])


def image(nom, couleur, y):
    chemin = os.path.join(tex, nom + ".png")
    img = bpy.data.images.load(chemin, check_existing=True)
    img.name = nom
    img.colorspace_settings.name = couleur
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; n.location = (-500, y); n.label = nom
    return n


bc = image("T_Prop_FontaineCorrompue_BC", "sRGB", 300)
nt.links.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
orm = image("T_Prop_FontaineCorrompue_ORM", "Non-Color", 0)
sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-200, 0)
nt.links.new(orm.outputs["Color"], sep.inputs["Color"])
nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
nrm = image("T_Prop_FontaineCorrompue_N", "Non-Color", -300)
nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.location = (-200, -300)
nt.links.new(nrm.outputs["Color"], nmap.inputs["Color"])
nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

lo.data.materials.clear()
lo.data.materials.append(mat)
# images orphelines du bake (bakes intermediaires)
for img in list(bpy.data.images):
    if img.users == 0:
        bpy.data.images.remove(img)

bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "materiau": mat.name,
                               "images": sorted(i.name for i in bpy.data.images),
                               "low_tris": len(lo.data.polygons)}))
