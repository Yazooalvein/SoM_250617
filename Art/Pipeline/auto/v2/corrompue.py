# Fontaine corrompue V2 derivee de la geometrie de la sacree V2 : meme maillage (transition alignee), texture ternie + fissures + veines
# violettes (bake CPU), cristaux mana en 2e slot. Usage : blender -b --factory-startup -P corrompue.py
import bpy, json, math, os, random, shutil, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import veg

S, C = "Prop_FontaineSacree_V2", "Prop_FontaineCorrompue_V2"
src = f"C:/AI/Blender/{S}"; out = f"C:/AI/Blender/{C}/export"; os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f"{src}/SK_{S}_T12_export.blend")
for o in list(bpy.data.objects):
    if o.name != "SM_" + S: bpy.data.objects.remove(o, do_unlink=True)
ob = bpy.data.objects["SM_" + S]; ob.name = ob.data.name = "SM_" + C
random.seed(7)

# ---------- texture
m = bpy.data.materials.new("M_" + C); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
tex = N("ShaderNodeTexImage"); tex.image = bpy.data.images.load(f"{src}/export/T_{S}_BC.png")
geo = N("ShaderNodeTexCoord")
hsv = N("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.3; hsv.inputs["Value"].default_value = 0.3; L(tex.outputs["Color"], hsv.inputs["Color"])


def math_(op, a, b=None):
    n = N("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, float): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    return n.outputs[0]


def noisef(scale, offset=0.0):
    mp = N("ShaderNodeMapping"); L(geo.outputs["Object"], mp.inputs["Vector"]); mp.inputs["Location"].default_value = (offset, offset, offset)
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4; L(mp.outputs["Vector"], n.inputs["Vector"])
    return n.outputs["Fac"]


def crack(scale, width, offset):
    # fissures : bords de cellules Voronoi, coordonnees deformees par du bruit
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5; L(geo.outputs["Object"], nz.inputs["Vector"])
    add = N("ShaderNodeVectorMath"); add.operation = 'MULTIPLY_ADD'; L(nz.outputs["Color"], add.inputs[0])
    add.inputs[1].default_value = (0.25, 0.25, 0.25); L(geo.outputs["Object"], add.inputs[2])
    v = N("ShaderNodeTexVoronoi"); v.feature = 'DISTANCE_TO_EDGE'; v.inputs["Scale"].default_value = scale; L(add.outputs[0], v.inputs["Vector"])
    line = math_('LESS_THAN', v.outputs["Distance"], width)
    return math_('MULTIPLY', line, math_('GREATER_THAN', noisef(2.2, offset), 0.5))


def mix(fac, a, color):
    n = N("ShaderNodeMix"); n.data_type = 'RGBA'; L(fac, n.inputs["Factor"]); L(a, n.inputs["A"]); n.inputs["B"].default_value = (*color, 1)
    return n.outputs["Result"]


col = mix(math_('MULTIPLY', math_('GREATER_THAN', noisef(3.5, 3.0), 0.5), 0.8), hsv.outputs["Color"], (0.035, 0.022, 0.045))  # salissures
col = mix(crack(9.0, 0.035, 5.0), col, (0.008, 0.004, 0.012))
col = mix(crack(4.0, 0.05, 11.0), col, (0.36, 0.015, 0.85))  # veines mana
em = N("ShaderNodeEmission"); L(col, em.inputs["Color"])
mo = N("ShaderNodeOutputMaterial"); L(em.outputs[0], mo.inputs["Surface"])
img = bpy.data.images.new(f"T_{C}_BC", 2048, 2048)
tgt = N("ShaderNodeTexImage"); tgt.image = img; nt.nodes.active = tgt
ob.data.materials.clear(); ob.data.materials.append(m)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
bpy.context.view_layer.update()
if ob.name not in sc.collection.all_objects: sc.collection.objects.link(ob)
bpy.context.view_layer.update()
for o in sc.collection.all_objects: o.select_set(False)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.bake(type='EMIT', margin=12)
img.filepath_raw = f"{out}/T_{C}_BC.png"; img.file_format = 'PNG'; img.save()
for k in ("N", "ORM"): shutil.copy(f"{src}/export/T_{S}_{k}.png", f"{out}/T_{C}_{k}.png")

# ---------- cristaux (2e slot, palette), ancres sur la surface
mn, mx = veg.bbox(ob); H = mx.z - mn.z
ob.data.materials.clear(); ob.data.materials.append(veg.mat("M_" + C, img, 0.8))
pal = bpy.data.images.load(f"{veg.TEX}/T_Veg_Palette.png")
B = veg.Build(); verts = [(v.co.copy(), v.normal.copy()) for v in ob.data.vertices]
for lo, hi, n, size in ((0.0, 0.12, 6, 0.22), (0.45, 0.65, 3, 0.16), (0.8, 1.0, 1, 0.14)):
    band = [(p, nr) for p, nr in verts if lo * H <= p.z <= hi * H and nr.z > -0.2 and math.hypot(p.x, p.y) > 0.3 * max(math.hypot(q.x, q.y) for q, _ in verts if lo * H <= q.z <= hi * H)]
    chosen = []
    random.shuffle(band)
    for p, nr in band:
        if all((p - q).length > 0.28 for q in chosen):
            chosen.append(p)
            d = (nr + Vector((0, 0, 0.8))).normalized()
            for k in range(random.randint(3, 5)):
                B.crystal(p + veg.rnd() * 0.045, d + veg.rnd() * 0.55, size * random.uniform(0.45, 1.0), size * 0.14)
        if len(chosen) >= n: break
# grosses racines corrompues qui escaladent la fontaine (3e slot : ecorce sombre veinee)
R = veg.Build()
rmax = max(math.hypot(p.x, p.y) for p, _ in verts)


def rayon(z):
    band = [math.hypot(p.x, p.y) for p, _ in verts if abs(p.z - z) < 0.04]
    return max(band) if band else 0.2


for k in range(6):
    a0 = 6.283 * k / 6 + random.uniform(-0.25, 0.25); tour = random.uniform(0.5, 1.6) * (1 if k % 2 else -1)
    top = H * (random.uniform(0.62, 0.9) if k % 3 == 0 else random.uniform(0.25, 0.55))
    pts = [Vector((math.cos(a0) * rmax * 1.12, math.sin(a0) * rmax * 1.12, 0.0))]
    for i in range(1, 17):
        t = i / 16; z = top * t; a = a0 + tour * t
        r = max(rayon(min(z, H)) * (0.95 if t > 0.15 else 1.0) + 0.02, rmax * (1 - t * 2.6))
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z + 0.03 * math.sin(t * 9 + k))))
    w = random.uniform(0.055, 0.085)
    pts.insert(0, pts[0] * 1.14 + Vector((0, 0, -0.03)))
    R.tube(pts, [0.006] + [w * (1 - 0.85 * i / 16) for i in range(17)], sides=9)
    for j in (5, 9):
        d = Vector((math.cos(a0 + j), math.sin(a0 + j), 0.5))
        R.tube([pts[j], pts[j] + d * 0.09, pts[j] + d * 0.16 + Vector((0, 0, 0.07))], [w * 0.4, w * 0.22, 0.004], sides=5)
veg.bark("T_Veg_BarkRacine", (95, 45, 70), True)
rm = bpy.data.meshes.new("rac"); rm.from_pydata(R.V, [], R.F); rm.update()
ruv = rm.uv_layers.new(name=ob.data.uv_layers[0].name)
for p in rm.polygons:
    for li, q in zip(p.loop_indices, R.U[p.index]): ruv.data[li].uv = q
    p.use_smooth = True
rm.materials.append(veg.mat("M_Veg_Racine", bpy.data.images.load(f"{veg.TEX}/T_Veg_BarkRacine.png")))
rac = bpy.data.objects.new("rac", rm); sc.collection.objects.link(rac); rac.select_set(True)
me = bpy.data.meshes.new("cr"); me.from_pydata(B.V, [], B.F); me.update()
uv = me.uv_layers.new(name=ob.data.uv_layers[0].name)
for p in me.polygons:
    for li, c in zip(p.loop_indices, B.U[p.index]): uv.data[li].uv = c
me.materials.append(veg.mat("M_Veg_Palette", pal, 0.3))
cr = bpy.data.objects.new("cr", me); sc.collection.objects.link(cr)
cr.select_set(True); bpy.ops.object.join()
bpy.ops.export_scene.fbx(filepath=f"{out}/SM_{C}.fbx", use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE',
                         apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y')
bpy.ops.wm.save_as_mainfile(filepath=f"C:/AI/Blender/{C}/{C}.blend")

# ---------- planche : V1 corrompue | V2 corrompue | V2 sacree


def charge(name, folder):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"C:/AI/Blender/{folder}/export/SM_{folder}.fbx")
    o = next(x for x in set(bpy.data.objects) - before if x.type == 'MESH')
    o.data.materials.clear(); o.data.materials.append(veg.mat(name, bpy.data.images.load(f"C:/AI/Blender/{folder}/export/T_{folder}_BC.png")))
    return o


v1 = charge("v1", "Prop_FontaineCorrompue"); sa = charge("sa", S)
bpy.context.view_layer.update()
w = max((veg.bbox(o)[1] - veg.bbox(o)[0]).x for o in (v1, ob, sa)) * 1.08
for o, x in ((v1, -w), (ob, 0.0), (sa, w)):
    a, b = veg.bbox(o); o.location.x += x - (a.x + b.x) / 2
bpy.context.view_layer.update()
veg.render([v1, ob, sa], os.path.join(veg.PLANCHES, C + ".png"))
print("@@JSON@@" + json.dumps({"ok": True, "dims": [round(x, 3) for x in (mx - mn)]}))
