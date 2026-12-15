# T12 retouche -- veines violettes du concept + croc blanc, ajoutes apres coup
#   TRELLIS.2 n'a pas genere les veines fines du concept v02 (lissees) ni le croc blanc (peint mauve).
#   1. Bake EMIT d'un masque procedural en espace objet, pose de repos :
#        R = veines (Voronoi distance-aux-bords, deforme par du bruit, limite a des plaques)
#        G = croc (ellipse en espace objet sur la pointe sous le museau)
#   2. Composition numpy dans l'espace texture :
#        T_Lapyn_BC  : veines violettes (hors yeux), croc blanc casse
#        T_Lapyn_ORM : croc moins rugueux
#        T_Lapyn_E   : nouveau masque d'emission (niveaux de gris, Non-Color) = veines
#   3. M_Lapyn : Emission = T_Lapyn_E x violet x force ; rendus de controle.
# Les textures d'origine sont copiees dans <textures>_avant_veines/ avant ecrasement (une seule fois).
# Usage : run_in_blender.py --blend SK_Lapyn_T12_export.blend t12_02_veines.py -- <blend_sortie> <dossier_textures> <dossier_rendus> [graine]
import bpy, json, math, os, shutil, sys
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out_blend, tex_dir, render_dir = args[:3]
seed = float(args[3]) if len(args) > 3 else 0.0
os.makedirs(render_dir, exist_ok=True)

# --- reglages -----------------------------------------------------------------------------------
VIOLET_BC = np.array([0.42, 0.10, 0.72])     # couleur de la veine dans la BaseColor (sRGB)
VIOLET_EMIT = (0.35, 0.03, 1.0, 1.0)         # couleur d'emission dans Blender (lineaire)
EMIT_FORCE = 3.0
BLANC_CROC = np.array([0.90, 0.88, 0.85])
RES = 2048

lo = bpy.data.objects["SK_Lapyn"]
arm = bpy.data.objects["Armature"]
arm.data.pose_position = "REST"
me = lo.data
mat_main = me.materials[0]
mat_bouche = me.materials[1]
assert mat_main.name == "M_Lapyn" and mat_bouche.name == "M_Lapyn_Bouche"

# --- 1. materiau de bake ------------------------------------------------------------------------
bake_img = bpy.data.images.new("_bake_masques", RES, RES, alpha=False, float_buffer=True)
bake_img.colorspace_settings.name = "Non-Color"


def bake_material(name, with_masks):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs["Emission"], o.inputs["Surface"])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bake_img
    nt.nodes.active = t
    if not with_masks:
        em.inputs["Color"].default_value = (0, 0, 0, 1)
        return m
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # deformation du reseau par un bruit (fissures irregulieres)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"; nz.inputs["W"].default_value = seed
    nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    off = nt.nodes.new("ShaderNodeVectorMath"); off.operation = "SUBTRACT"
    nt.links.new(nz.outputs["Color"], off.inputs[0]); off.inputs[1].default_value = (0.5, 0.5, 0.5)
    sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 0.22
    nt.links.new(off.outputs[0], sc_.inputs[0])
    pos = nt.nodes.new("ShaderNodeVectorMath"); pos.operation = "ADD"
    nt.links.new(tc.outputs["Object"], pos.inputs[0]); nt.links.new(sc_.outputs[0], pos.inputs[1])

    def lignes(scale, width):
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.voronoi_dimensions = "4D"; vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["W"].default_value = seed * 1.7
        vo.inputs["Scale"].default_value = scale
        nt.links.new(pos.outputs[0], vo.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
        mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = width
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
        return mr

    principal = lignes(3.2, 0.022)
    # cassures : une partie des aretes du Voronoi est effacee -> fissures ouvertes et ramifiees, pas des cellules fermees
    cz = nt.nodes.new("ShaderNodeTexNoise")
    cz.noise_dimensions = "4D"; cz.inputs["W"].default_value = seed + 5.0
    cz.inputs["Scale"].default_value = 5.0; cz.inputs["Detail"].default_value = 3.0
    nt.links.new(pos.outputs[0], cz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMapRange"); cr.clamp = True
    cr.inputs["From Min"].default_value = 0.45; cr.inputs["From Max"].default_value = 0.55
    nt.links.new(cz.outputs["Fac"], cr.inputs["Value"])
    lines = nt.nodes.new("ShaderNodeMath"); lines.operation = "MULTIPLY"
    nt.links.new(principal.outputs[0], lines.inputs[0]); nt.links.new(cr.outputs[0], lines.inputs[1])
    # plaques : les veines n'apparaissent que par zones (comme le concept)
    pz = nt.nodes.new("ShaderNodeTexNoise")
    pz.noise_dimensions = "4D"; pz.inputs["W"].default_value = seed + 11.0
    pz.inputs["Scale"].default_value = 1.6; pz.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], pz.inputs["Vector"])
    pr = nt.nodes.new("ShaderNodeMapRange"); pr.clamp = True
    pr.inputs["From Min"].default_value = 0.50; pr.inputs["From Max"].default_value = 0.60
    nt.links.new(pz.outputs["Fac"], pr.inputs["Value"])
    veines = nt.nodes.new("ShaderNodeMath"); veines.operation = "MULTIPLY"
    nt.links.new(lines.outputs[0], veines.inputs[0]); nt.links.new(pr.outputs[0], veines.inputs[1])
    # croc : volume en espace objet autour de la pointe sous le museau (mesure : x +-0.04, y < -0.398, z 0.21-0.29)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def bande(sock, lo_, hi_, soft):
        a = nt.nodes.new("ShaderNodeMapRange"); a.clamp = True
        a.inputs["From Min"].default_value = lo_ - soft; a.inputs["From Max"].default_value = lo_
        nt.links.new(sock, a.inputs["Value"])
        b = nt.nodes.new("ShaderNodeMapRange"); b.clamp = True
        b.inputs["From Min"].default_value = hi_ + soft; b.inputs["From Max"].default_value = hi_
        nt.links.new(sock, b.inputs["Value"])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(a.outputs[0], mm.inputs[0]); nt.links.new(b.outputs[0], mm.inputs[1])
        return mm

    # les levres avancent autant que le croc (z 0.20 et 0.30) : ellipse en X/Z, pointue en haut et en bas, plutot qu'une boite
    by = bande(sep.outputs["Y"], -0.5, -0.398, 0.003)

    def carre_norm(sock, centre, rayon):
        s = nt.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = centre
        nt.links.new(sock, s.inputs[0])
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = rayon
        nt.links.new(s.outputs[0], d.inputs[0])
        p = nt.nodes.new("ShaderNodeMath"); p.operation = "MULTIPLY"
        nt.links.new(d.outputs[0], p.inputs[0]); nt.links.new(d.outputs[0], p.inputs[1])
        return p

    ex = carre_norm(sep.outputs["X"], 0.0, 0.044)
    ez = carre_norm(sep.outputs["Z"], 0.252, 0.052)
    esum = nt.nodes.new("ShaderNodeMath"); esum.operation = "ADD"
    nt.links.new(ex.outputs[0], esum.inputs[0]); nt.links.new(ez.outputs[0], esum.inputs[1])
    ell = nt.nodes.new("ShaderNodeMapRange"); ell.clamp = True
    ell.inputs["From Min"].default_value = 1.0; ell.inputs["From Max"].default_value = 0.85
    nt.links.new(esum.outputs[0], ell.inputs["Value"])
    croc = nt.nodes.new("ShaderNodeMath"); croc.operation = "MULTIPLY"
    nt.links.new(ell.outputs[0], croc.inputs[0]); nt.links.new(by.outputs[0], croc.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    nt.links.new(veines.outputs[0], comb.inputs["Red"]); nt.links.new(croc.outputs[0], comb.inputs["Green"])
    nt.links.new(comb.outputs["Color"], em.inputs["Color"])
    return m


tmp_main = bake_material("_bake_main", True)
tmp_bouche = bake_material("_bake_bouche", False)
me.materials[0] = tmp_main
me.materials[1] = tmp_bouche

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 1
sc.render.bake.margin = 16
for o in bpy.context.view_layer.objects:
    o.select_set(False)
lo.hide_set(False); lo.select_set(True)
bpy.context.view_layer.objects.active = lo
res = bpy.ops.object.bake(type="EMIT")
assert res == {"FINISHED"}, res

masks = np.empty(RES * RES * 4, dtype=np.float32)
bake_img.pixels.foreach_get(masks)
masks = masks.reshape(RES, RES, 4)
veines = np.clip(masks[..., 0], 0, 1)
croc = np.clip(masks[..., 1], 0, 1)

me.materials[0] = mat_main
me.materials[1] = mat_bouche
for m in (tmp_main, tmp_bouche):
    bpy.data.materials.remove(m)

# --- 2. composition -----------------------------------------------------------------------------
backup = tex_dir.rstrip("/\\") + "_avant_veines"
if not os.path.isdir(backup):
    os.makedirs(backup)
    for n in ("T_Lapyn_BC.png", "T_Lapyn_ORM.png"):
        shutil.copy2(os.path.join(tex_dir, n), os.path.join(backup, n))


def load_rgba(name):
    img = bpy.data.images.load(os.path.join(backup, name), check_existing=False)
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(img.size[1], img.size[0], 4)
    bpy.data.images.remove(img)
    return a


bc = load_rgba("T_Lapyn_BC.png")
orm = load_rgba("T_Lapyn_ORM.png")

# yeux : bleu-violet de la BC d'origine, dilates, exclus des veines
r, g, b = bc[..., 0], bc[..., 1], bc[..., 2]
yeux = (b > 60 / 255) & (b > g + 30 / 255) & (b > r + 25 / 255)
for _ in range(10):
    yeux = yeux | np.roll(yeux, 1, 0) | np.roll(yeux, -1, 0) | np.roll(yeux, 1, 1) | np.roll(yeux, -1, 1)
veines = veines * (~yeux) * (1.0 - croc)

v = veines[..., None]
out_bc = bc.copy()
out_bc[..., :3] = bc[..., :3] * (1 - 0.9 * v) + VIOLET_BC * 0.9 * v
c = croc[..., None]
out_bc[..., :3] = out_bc[..., :3] * (1 - c) + BLANC_CROC * c
out_orm = orm.copy()
out_orm[..., 1] = orm[..., 1] * (1 - croc) + 0.35 * croc   # rugosite du croc
out_orm[..., 0] = orm[..., 0] * (1 - croc) + 1.0 * croc    # pas d'AO sombre sur le croc
out_e = np.zeros_like(bc)
out_e[..., 0] = out_e[..., 1] = out_e[..., 2] = veines ** 1.5   # coeur de la veine plus lumineux que ses bords
out_e[..., 3] = 1.0


def save(name, arr, colorspace):
    img = bpy.data.images.get(name)
    if img is None or tuple(img.size) != (RES, RES):
        if img is not None:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(name, RES, RES, alpha=False)
    img.colorspace_settings.name = colorspace
    img.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
    path = os.path.join(tex_dir, name + ".png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    img.reload()
    return path


save("T_Lapyn_BC", out_bc, "sRGB")
save("T_Lapyn_ORM", out_orm, "Non-Color")
save("T_Lapyn_E", out_e, "Non-Color")
bpy.data.images.remove(bake_img)

# --- 3. emission dans M_Lapyn -------------------------------------------------------------------
nt = mat_main.node_tree
bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
for n in [n for n in nt.nodes if n.label in ("T_Lapyn_E", "Emission_violet")]:
    nt.nodes.remove(n)
et = nt.nodes.new("ShaderNodeTexImage"); et.image = bpy.data.images["T_Lapyn_E"]; et.label = "T_Lapyn_E"; et.location = (-500, -600)
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.label = "Emission_violet"
mix.inputs["Factor"].default_value = 1.0
mix.inputs["B"].default_value = VIOLET_EMIT
mix.location = (-200, -600)
nt.links.new(et.outputs["Color"], mix.inputs["A"])
nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = EMIT_FORCE

stats = {"veines_couverture_pct": round(float((veines > 0.3).mean() * 100), 2),
         "croc_px": int((croc > 0.5).sum()), "yeux_px": int(yeux.sum())}
bpy.ops.wm.save_as_mainfile(filepath=out_blend)

# --- 4. rendus de controle ----------------------------------------------------------------------
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = 900
sc.render.film_transparent = False
if sc.world is None:
    sc.world = bpy.data.worlds.new("w")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.78, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
cam_d = bpy.data.cameras.new("_cam"); cam = bpy.data.objects.new("_cam", cam_d); sc.collection.objects.link(cam)
sc.camera = cam; cam_d.lens = 60
sun = bpy.data.lights.new("_sun", "SUN"); sun.energy = 2.5
so = bpy.data.objects.new("_sun", sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(45), 0, math.radians(30))
centre = Vector((0, 0, 0.5))
rendus = []
for nom, d in (("face", Vector((0.45, -2.4, 0.35))), ("dos", Vector((-0.9, 2.2, 0.5))), ("profil", Vector((2.4, -0.3, 0.3))), ("croc", Vector((0.12, -1.1, -0.2)))):
    cible = Vector((0, -0.38, 0.27)) if nom == "croc" else centre
    cam.location = cible + d
    cam.rotation_euler = (cible - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(render_dir, f"veines_{nom}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

print("@@JSON@@" + json.dumps({"ok": True, "blend": out_blend, "textures": tex_dir, "sauvegarde": backup,
                               "rendus": rendus, **stats}))
