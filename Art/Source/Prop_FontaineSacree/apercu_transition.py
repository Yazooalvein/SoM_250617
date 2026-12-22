# Apercu video de la transition fontaine corrompue -> sacree (maquette Blender, le rendu final sera fait dans UE).
# Usage : run_in_blender.py --empty apercu_transition.py -- <dossier_sortie>
import bpy, math, os, random, sys, json
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
random.seed(3)
sc = bpy.context.scene
FPS, N = 24, 144  # 6 s
D0, D1 = 30, 86   # front de dissolution : debut, fin


def charge(nom):
    f = f"C:/AI/Blender/{nom}/SK_{nom}_T12_export.blend"
    with bpy.data.libraries.load(f) as (src, dst):
        dst.objects = [n for n in src.objects if n == f"SM_{nom}"]
    ob = dst.objects[0]
    sc.collection.objects.link(ob)
    bpy.context.view_layer.update()
    return ob


def mesures(ob):
    P = [ob.matrix_world @ v.co for v in ob.data.vertices]
    haut = [p for p in P if p.z > 1.32]
    axe = Vector(((min(p.x for p in haut) + max(p.x for p in haut)) / 2, (min(p.y for p in haut) + max(p.y for p in haut)) / 2, 0))
    prof = {}
    for p in P:
        k = int(p.z / 0.03)
        prof.setdefault(k, []).append(math.hypot(p.x - axe.x, p.y - axe.y))
    r = {k: sorted(v)[int(len(v) * 0.9)] for k, v in prof.items()}
    zone = {k: v for k, v in r.items() if 0.6 < k * 0.03 < 1.15}
    rmax = max(zone.values())
    bord = max(k for k, v in zone.items() if v > 0.85 * rmax) * 0.03 + 0.03
    return axe, bord, rmax


cor, sac = charge("Prop_FontaineCorrompue"), charge("Prop_FontaineSacree")
infos = {}
for ob in (cor, sac):
    axe, bord, rmax = mesures(ob)
    ob.location -= axe
    infos[ob.name] = {"axe": [round(axe.x, 3), round(axe.y, 3)], "bord_vasque": round(bord, 3), "rayon_vasque": round(rmax, 3)}
print("MESURES", json.dumps(infos))
BORD, RAYON = infos[sac.name]["bord_vasque"], infos[sac.name]["rayon_vasque"]
bc_ = infos[cor.name]["bord_vasque"]
top = max(v.co.z for v in cor.data.vertices)
for v in cor.data.vertices:
    z = v.co.z
    pass  # recalage fait dans t13_recalage.py


def cle(valeur, frames):
    for f, v in frames:
        valeur.default_value = v
        valeur.keyframe_insert("default_value", frame=f)


def materiau(ob, sacre):
    ancien = ob.data.materials[0]
    img = {}
    for n in ancien.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            for s in ("BC", "ORM", "N"):
                if os.path.splitext(n.image.name)[0].endswith("_" + s): img[s] = n.image
    m = bpy.data.materials.new(ob.name + "_anim"); m.use_nodes = True
    T = m.node_tree; T.nodes.clear(); L = T.links.new

    def nd(t, **kw):
        x = T.nodes.new(t)
        for k, v in kw.items(): setattr(x, k, v)
        return x

    def math_(op, a, b=None):
        x = nd("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L(v, x.inputs[i])
        return x.outputs[0]

    bc = nd("ShaderNodeTexImage", image=img["BC"])
    orm = nd("ShaderNodeTexImage", image=img["ORM"])
    sep = nd("ShaderNodeSeparateColor"); L(orm.outputs["Color"], sep.inputs["Color"])
    nt = nd("ShaderNodeTexImage", image=img["N"])
    nm = nd("ShaderNodeNormalMap"); L(nt.outputs["Color"], nm.inputs["Color"])
    bsdf = nd("ShaderNodeBsdfPrincipled")
    L(bc.outputs["Color"], bsdf.inputs["Base Color"]); L(sep.outputs["Green"], bsdf.inputs["Roughness"])
    L(sep.outputs["Blue"], bsdf.inputs["Metallic"]); L(nm.outputs["Normal"], bsdf.inputs["Normal"])

    # masque violet (veines / gemmes) tire de la couleur : bleu et rouge au-dessus du vert
    c = nd("ShaderNodeSeparateColor"); L(bc.outputs["Color"], c.inputs["Color"])
    violet = math_("SUBTRACT", math_("MINIMUM", c.outputs["Red"], c.outputs["Blue"]), c.outputs["Green"])
    violet = math_("MINIMUM", math_("MAXIMUM", math_("MULTIPLY", math_("SUBTRACT", violet, 0.03), 14.0), 0.0), 1.0)
    force = nd("ShaderNodeValue")
    if sacre:
        cle(force.outputs[0], [(1, 0.8), (D1, 0.8), (D1 + 8, 2.5), (N, 1.0)])
    else:
        cle(force.outputs[0], [(1, 0.4), (8, 1.4), (14, 0.4), (20, 1.8), (25, 0.7), (30, 2.6), (D1, 1.0)])

    geo = nd("ShaderNodeNewGeometry")
    xyz = nd("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], xyz.inputs[0])
    bruit = nd("ShaderNodeTexNoise"); bruit.inputs["Scale"].default_value = 7.0; L(geo.outputs["Position"], bruit.inputs["Vector"])
    z = math_("ADD", xyz.outputs["Z"], math_("MULTIPLY", math_("SUBTRACT", bruit.outputs["Fac"], 0.5), 0.16))
    front = nd("ShaderNodeValue"); cle(front.outputs[0], [(1, -0.25), (D0, -0.25), (D1, 1.75)])
    d = math_("SUBTRACT", z, front.outputs[0])
    liseret = math_("MAXIMUM", math_("SUBTRACT", 1.0, math_("DIVIDE", math_("ABSOLUTE", d), 0.028)), 0.0)

    e1 = nd("ShaderNodeEmission"); e1.inputs["Color"].default_value = (0.55, 0.02, 1.0, 1) if not sacre else (0.75, 0.2, 1.0, 1)
    L(math_("MULTIPLY", violet, force.outputs[0]), e1.inputs["Strength"])
    e2 = nd("ShaderNodeEmission"); e2.inputs["Color"].default_value = (1.0, 0.42, 0.03, 1)
    L(math_("MULTIPLY", liseret, 5.0), e2.inputs["Strength"])
    a1 = nd("ShaderNodeAddShader"); L(bsdf.outputs[0], a1.inputs[0]); L(e1.outputs[0], a1.inputs[1])
    a2 = nd("ShaderNodeAddShader"); L(a1.outputs[0], a2.inputs[0]); L(e2.outputs[0], a2.inputs[1])
    visible = math_("LESS_THAN", d, 0.0) if sacre else math_("GREATER_THAN", d, 0.0)
    tr = nd("ShaderNodeBsdfTransparent")
    mix = nd("ShaderNodeMixShader"); L(visible, mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(a2.outputs[0], mix.inputs[2])
    sortie = nd("ShaderNodeOutputMaterial"); L(mix.outputs[0], sortie.inputs["Surface"])
    ob.data.materials[0] = m
    m.use_transparent_shadow = True
    # hors transition, une seule des deux fontaines est rendue (sinon l invisible ombre l autre)
    for f, cache in (((1, True), (D0, False)) if sacre else ((1, False), (D1 + 4, True))):
        ob.hide_render = cache; ob.keyframe_insert("hide_render", frame=f)


materiau(cor, False)
materiau(sac, True)


def simple(nom, couleur, emission=0.0, alpha=1.0, rugosite=0.5):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Emission Color"].default_value = (*couleur, 1)
    b.inputs["Emission Strength"].default_value = emission
    b.inputs["Alpha"].default_value = alpha
    return m


# eau : surface qui monte dans la vasque, puis quatre filets en arc
eau = simple("eau", (0.25, 0.7, 1.0), 0.7, 0.75, 0.05)
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=RAYON * 0.86, fill_type="NGON")
nappe = bpy.context.object; nappe.data.materials.append(eau)
for f, z in ((1, BORD - 0.16), (D1 - 6, BORD - 0.16), (D1 + 22, BORD - 0.035)):
    nappe.location.z = z; nappe.keyframe_insert("location", frame=f)
for f, s in ((1, 0.0), (D1 - 7, 0.0), (D1 - 6, 0.7), (D1 + 22, 1.0)):
    nappe.scale = (s, s, s); nappe.keyframe_insert("scale", frame=f)
for i in range(4):
    a = math.radians(-90 + 45 + 90 * i)
    cu = bpy.data.curves.new("jet", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.014; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(15)
    for k in range(16):
        t = k / 15
        r = 0.05 + 0.24 * t
        h = 1.22 + 0.12 * t * 2 - (1.22 + 0.24 - BORD + 0.03) * t * t
        sp.points[k].co = (r * math.cos(a), r * math.sin(a), h, 1)
    j = bpy.data.objects.new("jet", cu); sc.collection.objects.link(j); cu.materials.append(eau)
    for f, v in ((1, 0.0), (D1 - 2, 0.0), (D1 + 14, 1.0)):
        cu.bevel_factor_end = v; cu.keyframe_insert("bevel_factor_end", frame=f)
    for f, cache in ((1, True), (D1 - 1, False)):
        j.hide_render = cache; j.keyframe_insert("hide_render", frame=f)

# poussieres dorees qui s'elevent pendant et apres le front
orm_ = simple("poussiere", (1.0, 0.6, 0.15), 12.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
graine = bpy.context.object; mesh = graine.data; mesh.materials.append(orm_); bpy.data.objects.remove(graine)
for i in range(150):
    o = bpy.data.objects.new("p", mesh); sc.collection.objects.link(o)
    a, r = random.uniform(0, 6.283), random.uniform(0.3, 0.95)
    f0 = int(random.uniform(D0, N - 30)); z0 = random.uniform(0.05, 1.2)
    t = random.uniform(0.004, 0.011)
    for f, z, s in ((1, z0, 0), (f0 - 1, z0, 0), (f0, z0, t), (f0 + 30, z0 + 0.35, t), (f0 + 44, z0 + 0.5, 0)):
        o.location = (r * math.cos(a), r * math.sin(a), z); o.scale = (s, s, s)
        o.keyframe_insert("location", frame=max(1, f)); o.keyframe_insert("scale", frame=max(1, f))

# decor : sol, lumieres, camera qui tourne doucement
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.005))
bpy.context.object.data.materials.append(simple("sol", (0.035, 0.04, 0.03), 0.0, 1.0, 0.95))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.06, 0.07, 0.11, 1); bg.inputs["Strength"].default_value = 1.0
soleil = bpy.data.lights.new("s", "SUN"); soleil.energy = 2.0; soleil.color = (0.8, 0.85, 1.0)
os_ = bpy.data.objects.new("s", soleil); sc.collection.objects.link(os_); os_.rotation_euler = (math.radians(45), 0, math.radians(35))
s2 = bpy.data.lights.new("f", "SUN"); s2.energy = 2.2; s2.color = (0.85, 0.85, 0.95)
of_ = bpy.data.objects.new("f", s2); sc.collection.objects.link(of_); of_.rotation_euler = (math.radians(58), 0, math.radians(-30))
pl = bpy.data.lights.new("p", "POINT"); pl.shadow_soft_size = 0.3
op = bpy.data.objects.new("p", pl); sc.collection.objects.link(op); op.location = (0.0, -0.9, 1.25)
for f, c, e in ((1, (0.5, 0.1, 1.0), 18), (D0, (0.5, 0.1, 1.0), 30), (D1, (1.0, 0.65, 0.25), 70), (N, (1.0, 0.7, 0.35), 50)):
    pl.color = c; pl.energy = e; pl.keyframe_insert("color", frame=f); pl.keyframe_insert("energy", frame=f)
cam = bpy.data.cameras.new("c"); cam.lens = 60
oc = bpy.data.objects.new("c", cam); sc.collection.objects.link(oc); sc.camera = oc
for f in range(1, N + 1, 4):
    a = math.radians(-90 - 14 + 28 * (f - 1) / (N - 1))
    oc.location = (4.0 * math.cos(a), 4.0 * math.sin(a), 1.9)
    oc.rotation_euler = (Vector((0, 0, 0.68)) - oc.location).to_track_quat("-Z", "Y").to_euler()
    oc.keyframe_insert("location", frame=f); oc.keyframe_insert("rotation_euler", frame=f)

sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = 800
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
im = sc.render.image_settings

# planche de controle (images cles) puis video
for f in (1, 46, 64, N):
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"cle_{f:03d}.png"); bpy.ops.render.render(write_still=True)
vignettes = [bpy.data.images.load(os.path.join(out, f"cle_{f:03d}.png")) for f in (1, 46, 64, N)]
pl_img = bpy.data.images.new("planche", 1600, 1600, alpha=True)
buf = [0.0] * (1600 * 1600 * 4)
for i, v in enumerate(vignettes):
    px = list(v.pixels)
    ox, oy = (i % 2) * 800, (1 - i // 2) * 800
    for y in range(800):
        d = ((oy + y) * 1600 + ox) * 4
        buf[d:d + 3200] = px[y * 3200:(y + 1) * 3200]
pl_img.pixels = buf
pl_img.filepath_raw = os.path.join(out, "planche.png"); pl_img.file_format = "PNG"; pl_img.save()
im.media_type = "VIDEO"
im.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"
sc.render.filepath = os.path.join(out, "fontaine_transition.mp4")
bpy.ops.render.render(animation=True)
print("FINI")
