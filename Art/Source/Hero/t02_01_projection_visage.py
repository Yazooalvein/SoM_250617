# Hero T02 -- projection du visage dessine (portrait Qwen) sur la tete TRELLIS.2, cuite dans la texture de base
# Usage : run_in_blender.py --blend <tete_import.blend> t02_01_projection_visage.py -- <portrait.png> <blend_sortie> <dossier_rendus>
# Calage : la vue de face orthographique de la tete correspond au portrait (c'est l'image d'entree de TRELLIS) :
#   hauteur du maillage = hauteur du sujet dans l'image, centres alignes.
# Poids de projection = visible de face (lancer de rayon) x masque du visage (polygone flou) x orientation vers la camera.
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

portrait, out, rdir = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(rdir, exist_ok=True)
ob = bpy.data.objects["SK_Hero"]
me = ob.data
mw = ob.matrix_world

# --- portrait : sujet = pixels eloignes du fond
img = bpy.data.images.load(portrait)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1, :, :3]  # ligne 0 = haut
bg = px[10, 10]
subj = np.abs(px - bg).sum(2) > 0.12
ys, xs = np.where(subj)
iy0, iy1, ix0, ix1 = ys.min(), ys.max(), xs.min(), xs.max()

# --- masque du visage (pixels, image 1024 de reference), flou sur les bords
POLY = [(330, 430), (700, 430), (738, 520), (722, 600), (672, 645), (622, 705), (520, 760),
        (418, 712), (368, 652), (318, 600), (298, 520)]
sx, sy = W / 1024.0, H / 1024.0
yy, xx = np.mgrid[0:H, 0:W]
inside = np.zeros((H, W), bool)
poly = [(x * sx, y * sy) for x, y in POLY]
j = len(poly) - 1
for i in range(len(poly)):  # test pair-impair
    xi, yi = poly[i]; xj, yj = poly[j]
    cond = ((yi > yy) != (yj > yy)) & (xx < (xj - xi) * (yy - yi) / (yj - yi + 1e-9) + xi)
    inside ^= cond
    j = i
mask = inside.astype(np.float32)
for _ in range(12):  # flou boite ~ 25 px
    mask = (mask + np.roll(mask, 2, 0) + np.roll(mask, -2, 0) + np.roll(mask, 2, 1) + np.roll(mask, -2, 1)) / 5

# --- calage maillage -> image : rendu de face (couleur de base seule) puis recalage par correlation de phase
co = np.array([mw @ v.co for v in me.vertices])
sc = bpy.context.scene
RS = 1024
cx = (co[:, 0].min() + co[:, 0].max()) / 2; cz = (co[:, 2].min() + co[:, 2].max()) / 2
OS = max(np.ptp(co[:, 0]), np.ptp(co[:, 2])) * 1.05
cam0 = bpy.data.objects.new("CamCal", bpy.data.cameras.new("CamCal")); sc.collection.objects.link(cam0)
cam0.data.type = 'ORTHO'; cam0.data.ortho_scale = OS
cam0.location = (cx, co[:, 1].min() - 2, cz); cam0.rotation_euler = (math.radians(90), 0, 0)
sc.camera = cam0
nt0 = me.materials[0].node_tree
b0 = next(n for n in nt0.nodes if n.type == 'BSDF_PRINCIPLED')
o0 = next(n for n in nt0.nodes if n.type == 'OUTPUT_MATERIAL')
surf0 = o0.inputs["Surface"].links[0].from_socket
e0 = nt0.nodes.new("ShaderNodeEmission")
nt0.links.new(b0.inputs["Base Color"].links[0].from_socket, e0.inputs["Color"])
nt0.links.new(e0.outputs["Emission"], o0.inputs["Surface"])
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = RS
sc.view_settings.view_transform = 'Standard'
w0 = sc.world or bpy.data.worlds.new("W"); sc.world = w0; w0.use_nodes = True
w0.node_tree.nodes["Background"].inputs[0].default_value = (bg[0] ** 2.2, bg[1] ** 2.2, bg[2] ** 2.2, 1)
calp = os.path.join(rdir, "calage_rendu_face.png"); sc.render.filepath = calp
bpy.ops.render.render(write_still=True)
nt0.links.new(surf0, o0.inputs["Surface"]); nt0.nodes.remove(e0)
rimg = bpy.data.images.load(calp)
R = np.array(rimg.pixels[:], dtype=np.float32).reshape(RS, RS, 4)[::-1, :, :3]
def grad(a):
    g = a.mean(2)
    return np.hypot(np.diff(g, axis=0, append=g[-1:]), np.diff(g, axis=1, append=g[:, -1:]))
GR0 = grad(R)
yy0, xx0 = np.mgrid[0:RS, 0:RS]
def search(GR, scales, win):
  best = None
  for a_ in scales:
    sy_ = np.clip((a_ * yy0 * (H / RS)).astype(int), 0, H - 1); sx_ = np.clip((a_ * xx0 * (W / RS)).astype(int), 0, W - 1)
    GP = grad(px[sy_, sx_]) * (win if win is not None else 1)
    F = np.fft.fft2(GR) * np.conj(np.fft.fft2(GP))
    c = np.real(np.fft.ifft2(F / (np.abs(F) + 1e-6)))
    k = np.unravel_index(np.argmax(c), c.shape)
    if best is None or c[k] > best[0]:
        ty, tx = [k[i] if k[i] < RS // 2 else k[i] - RS for i in (0, 1)]
        best = (float(c[k]), float(a_), ty, tx)
  return best
best = search(GR0, np.linspace(0.80, 1.25, 46), None)
_, A, TY, TX = best
# passe 2 : recherche directe (echelle, decalage) sur la zone du visage, gradients compares
pys = [y * sy / (A * (H / RS)) + TY for x, y in POLY]; pxs = [x * sx / (A * (W / RS)) + TX for x, y in POLY]
y0w, y1w, x0w, x1w = int(min(pys)), int(max(pys)), int(min(pxs)), int(max(pxs))
GPfull = grad(px)
D = 2
gy, gx = np.mgrid[y0w:y1w:D, x0w:x1w:D]
GRw = GR0[gy, gx]; GRw = (GRw - GRw.mean()) / (GRw.std() + 1e-6)
def score(a_, ty, tx):
    sy_ = np.clip((a_ * (gy - ty) * (H / RS)).astype(int), 0, H - 1); sx_ = np.clip((a_ * (gx - tx) * (W / RS)).astype(int), 0, W - 1)
    g = GPfull[sy_, sx_]; g = (g - g.mean()) / (g.std() + 1e-6)
    return float((GRw * g).mean())
best2 = max(((score(a_, TY + dy, TX + dx), a_, TY + dy, TX + dx)
             for a_ in np.arange(A - 0.06, A + 0.061, 0.01) for dy in range(-24, 25, 3) for dx in range(-24, 25, 3)))
_, A2, TY2, TX2 = best2
best = max(((score(a_, TY2 + dy, TX2 + dx), a_, TY2 + dy, TX2 + dx)
            for a_ in np.arange(A2 - 0.01, A2 + 0.0101, 0.0025) for dy in range(-3, 4) for dx in range(-3, 4)))
_, A, TY, TX = best
def to_px(x, z):
    rx = (x - cx) / OS * RS + RS / 2; ry = RS / 2 - (z - cz) / OS * RS
    return A * (rx - TX) * (W / RS), A * (ry - TY) * (H / RS)
s = A
# superposition de controle : rendu d'origine / portrait recale
sy_ = np.clip((A * (yy0 - TY) * (H / RS)).astype(int), 0, H - 1); sx_ = np.clip((A * (xx0 - TX) * (W / RS)).astype(int), 0, W - 1)
ov = 0.5 * R + 0.5 * px[sy_, sx_]
oi = bpy.data.images.new("ov", RS, RS); oi.pixels[:] = np.concatenate([ov[::-1], np.ones((RS, RS, 1), np.float32)], 2).ravel()
oi.filepath_raw = os.path.join(rdir, "calage_superposition.png"); oi.file_format = 'PNG'; oi.save()

# --- visibilite de face par lancer de rayon
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(ob, dg)
ymin = co[:, 1].min() - 1.0
nrm = np.array([(mw.to_3x3() @ v.normal).normalized() for v in me.vertices])
weights = np.zeros(len(me.vertices), np.float32)
uvpx = np.zeros((len(me.vertices), 2), np.float32)
for i, (x, y, z) in enumerate(co):
    u, v = to_px(x, z)
    uvpx[i] = (u, v)
    face = max(0.0, -nrm[i][1])
    if face < 0.2:
        continue
    hit = bvh.ray_cast(Vector((x, ymin, z)), Vector((0, 1, 0)))
    if hit[0] is None or abs(hit[0].y - y) > 0.004:
        continue
    ui, vi = int(min(max(u, 0), W - 1)), int(min(max(v, 0), H - 1))
    m = mask[vi, ui]
    t = min(1.0, max(0.0, (face - 0.25) / 0.35))
    weights[i] = m * t * t * (3 - 2 * t)

# --- lissage de la peau : sommets du visage dont la couleur du portrait est de la peau, elargis de 8 anneaux
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
def is_skin(i):
    u, v = uvpx[i]; c = px[int(min(max(v, 0), H - 1)), int(min(max(u, 0), W - 1))]
    lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    return lum > 0.5 and c[0] > c[1] > c[2] and (c[0] - c[2]) < 0.35
sel = {i for i in np.where(weights > 0.3)[0] if is_skin(i)}
ring = set(sel)
for _ in range(8):
    nxt = set()
    for i in ring:
        for e in bm.verts[i].link_edges:
            o = e.other_vert(bm.verts[i]).index
            if o not in sel and weights[o] > 0.02: nxt.add(o)
    sel |= nxt; ring = nxt
# sommets superposes (coutures de texture) = un seul point : on lisse par position soudee
key = {}
for v in bm.verts:
    key[v.index] = tuple(np.round(np.array(v.co) * 1e5).astype(np.int64))
groups = {}
for i, k in key.items(): groups.setdefault(k, []).append(i)
adj = {}
for e in bm.edges:
    ka, kb = key[e.verts[0].index], key[e.verts[1].index]
    if ka != kb:
        adj.setdefault(ka, set()).add(kb); adj.setdefault(kb, set()).add(ka)
pos = {k: Vector(bm.verts[g[0]].co) for k, g in groups.items()}
selk = {}
for i in sel:
    k = key[i]; selk[k] = max(selk.get(k, 0.0), float(min(1.0, weights[i] * 1.5)))
for it in range(20):
    new = {}
    for k, wk in selk.items():
        nb = adj.get(k)
        if not nb: continue
        avg = sum((pos[n] for n in nb), Vector()) / len(nb)
        new[k] = pos[k].lerp(avg, 0.5 * wk)
    pos.update(new)
for k in selk:
    for i in groups[k]: bm.verts[i].co = pos[k]
sm = sel
bm.to_mesh(me); bm.free(); me.update()
n_lisses = len(sm)

# --- UV de projection + attribut de poids
uvl = me.uv_layers.new(name="proj")
base_uv = me.uv_layers[0].name
for lp in me.loops:
    u, v = uvpx[lp.vertex_index]
    uvl.data[lp.index].uv = (u / W, 1 - v / H)
att = me.color_attributes.new("w_proj", 'FLOAT_COLOR', 'POINT')
for i, wv in enumerate(weights):
    att.data[i].color = (wv, wv, wv, 1)

# --- cuisson : base d'origine melangee au dessin selon le poids
mat = me.materials[0]
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
orig_tex = bsdf.inputs["Base Color"].links[0].from_node
orig_img = orig_tex.image
res = orig_img.size[0]
baked = bpy.data.images.new("T_Hero_Tete_BC", res, res, alpha=False)
baked.colorspace_settings.name = 'sRGB'
N = nt.nodes
uv0 = N.new("ShaderNodeUVMap"); uv0.uv_map = base_uv
uvp = N.new("ShaderNodeUVMap"); uvp.uv_map = "proj"
t0 = N.new("ShaderNodeTexImage"); t0.image = orig_img
tp = N.new("ShaderNodeTexImage"); tp.image = img; tp.extension = 'EXTEND'
at = N.new("ShaderNodeAttribute"); at.attribute_name = "w_proj"
mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
em = N.new("ShaderNodeEmission")
outn = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
old_surface = outn.inputs["Surface"].links[0].from_socket
L = nt.links
L.new(uv0.outputs["UV"], t0.inputs["Vector"]); L.new(uvp.outputs["UV"], tp.inputs["Vector"])
L.new(at.outputs["Fac"], mix.inputs["Factor"])
L.new(t0.outputs["Color"], mix.inputs["A"]); L.new(tp.outputs["Color"], mix.inputs["B"])
L.new(mix.outputs["Result"], em.inputs["Color"]); L.new(em.outputs["Emission"], outn.inputs["Surface"])
tgt = N.new("ShaderNodeTexImage"); tgt.image = baked
for n in N: n.select = False
tgt.select = True; N.active = tgt
sc.render.engine = 'CYCLES'
sc.cycles.samples = 1
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = 'GPU'
except Exception:
    pass
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
baked.filepath_raw = os.path.join(rdir, "T_Hero_Tete_BC.png"); baked.file_format = 'PNG'; baked.save()

# --- remise en place : la base de couleur cuite remplace l'originale
L.new(old_surface, outn.inputs["Surface"])
for n in (uv0, uvp, t0, tp, at, mix, em, tgt):
    N.remove(n)
orig_tex.image = baked
bpy.ops.wm.save_as_mainfile(filepath=out)

# --- rendus de controle + superposition de calage
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = sc.render.resolution_y = 1024
bb = [mw @ Vector(c) for c in ob.bound_box]
mn = Vector([min(c[i] for c in bb) for i in range(3)]); mx = Vector([max(c[i] for c in bb) for i in range(3)])
ctr = (mn + mx) / 2; size = max(mx - mn)
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.77, 1)
if "Sun" not in bpy.data.objects:
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    sc.collection.objects.link(sun)
cam = bpy.data.objects.get("Cam") or bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; sc.camera = cam
rendus = []
for name, d, scale, zoff in (("face", (0, -1, 0), 1.1, 0), ("trois_quarts", (0.7, -0.7, 0.1), 1.1, 0),
                              ("profil", (1, 0, 0), 1.1, 0), ("visage_face", (0, -1, 0), 0.55, 0.05),
                              ("visage_34", (0.7, -0.7, 0.05), 0.55, 0.05)):
    d = Vector(d).normalized()
    cam.data.ortho_scale = size * scale
    cam.location = ctr + Vector((0, 0, zoff)) + d * size * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"Hero_T02_proj_{name}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

print("@@JSON@@" + json.dumps({"ok": True, "img_bbox": [int(ix0), int(iy0), int(ix1), int(iy1)],
                               "calage": {"echelle": round(A, 3), "dy": int(TY), "dx": int(TX), "score": round(best[0], 4)}, "verts_lisses": n_lisses, "verts_projetes": int((weights > 0.05).sum()),
                               "verts_plein": int((weights > 0.95).sum()), "texture": baked.filepath_raw,
                               "base_uv": base_uv, "rendus": rendus}))
