# Hero T05 -- plan B : greffe de la tete T02 (visage projete) sur le corps T05 a tete de mannequin
# Usage : run_in_blender.py --blend <SK_Hero_T05_corps_import.blend> t05_01_greffe_mannequin.py -- <tete_T02_proj.blend> <hero_corps_mannequin.png> <blend_sortie> <dossier_rendus>
# Reperes mesures dans hero_corps_mannequin.png (1024) : crane y=51, menton y=169, axe x=497, cou jusqu'a y~205
# Tete (hero_tete_input.png) : bandeau y=375, menton y=750, axe x=514 ; recalage t02_01 (A, TY, TX)
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector

tete_blend, front_png, out, rdir = sys.argv[sys.argv.index("--") + 1:][:4]
os.makedirs(rdir, exist_ok=True)
MANN = {"top": 51, "chin": 169, "x": 497, "neck_lo": 200, "r_head": 46, "r_neck": 24}
TETE = {"band": 375, "chin": 750, "x": 514, "cut": 800}
A, TY, TX = 1.02, -28, 15
RS = 1024
R_BAND = 0.62     # distance bandeau-menton de la tete = R_BAND x hauteur du crane mannequin (0.54 fiche x 1.15 retour Nico)

body = bpy.data.objects["SK_Hero"]; body.name = "SK_Hero_Corps"
with bpy.data.libraries.load(tete_blend) as (src, dst):
    dst.objects = ["SK_Hero"]
head = dst.objects[0]; bpy.context.scene.collection.objects.link(head); head.name = "SK_Hero_Tete"

def verts_world(ob):
    mw = ob.matrix_world
    return np.array([mw @ v.co for v in ob.data.vertices])

# corps : pixels -> monde par la boite du sujet
img = bpy.data.images.load(front_png)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1, :, :3]
ys, xs = np.where(np.abs(px - px[10, 10]).sum(2) > 0.12)
cb = verts_world(body)
kb = (cb[:, 2].max() - cb[:, 2].min()) / (ys.max() - ys.min())
def body_z(py): return cb[:, 2].max() - (py - ys.min()) * kb
def body_x(pxl): return (cb[:, 0].min() + cb[:, 0].max()) / 2 + (pxl - (xs.min() + xs.max()) / 2) * kb

# tete : pixels du portrait -> monde
ch = verts_world(head)
cx = (ch[:, 0].min() + ch[:, 0].max()) / 2; cz = (ch[:, 2].min() + ch[:, 2].max()) / 2
OS = max(np.ptp(ch[:, 0]), np.ptp(ch[:, 2])) * 1.05
def head_z(py): return cz - ((py / A + TY) - RS / 2) * OS / RS

def axis(c, z0, z1, x0, r):
    m = (c[:, 2] >= min(z0, z1)) & (c[:, 2] <= max(z0, z1)) & (np.abs(c[:, 0] - x0) < r)
    sl = c[m]
    return Vector(((sl[:, 0].min() + sl[:, 0].max()) / 2, (sl[:, 1].min() + sl[:, 1].max()) / 2, 0))

# echelle
egg_h = body_z(MANN["top"]) - body_z(MANN["chin"])
k = R_BAND * egg_h / (head_z(TETE["band"]) - head_z(TETE["chin"]))
head.scale = [s * k for s in head.scale]
bpy.context.view_layer.update()
ch = verts_world(head)
# position : menton sur menton, axe du cou de la tete sur axe du cou mannequin
ah = axis(ch, head_z(TETE["chin"] + 15) * k, head_z(TETE["cut"]) * k, float(np.median(ch[:, 0])), 0.5 * np.ptp(ch[:, 0]))
ab = axis(cb, body_z(MANN["chin"] + 5), body_z(MANN["neck_lo"] - 10), body_x(MANN["x"]), MANN["r_neck"] * kb)
d = Vector((ab.x - ah.x, ab.y - ah.y, body_z(MANN["chin"]) - head_z(TETE["chin"]) * k))
head.location = head.location + d
bpy.context.view_layer.update()

def delete_where(ob, pred):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    mw = ob.matrix_world
    dele = [v for v in bm.verts if pred(v, mw @ v.co)]
    bmesh.ops.delete(bm, geom=dele, context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return len(dele)

# corps : supprime le crane du mannequin -- sommets beiges au-dessus du menton, et tout ce qui est au-dessus du menton pres de l'axe
def mat_image(ob):
    for m in ob.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].links:
                return n.inputs["Base Color"].links[0].from_node.image
def uv_of(ob):
    uvl = ob.data.uv_layers[0].data; res = {}
    for lp in ob.data.loops:
        res.setdefault(lp.vertex_index, uvl[lp.index].uv[:])
    return res
def colors(ob):
    im = mat_image(ob); w_, h_ = im.size
    pxx = np.array(im.pixels[:], dtype=np.float32).reshape(h_, w_, 4)
    uvs = uv_of(ob)
    out_ = np.zeros((len(ob.data.vertices), 3), np.float32)
    for i, (u, v) in uvs.items():
        out_[i] = pxx[int(min(max(v, 0), 0.9999) * h_), int(min(max(u, 0), 0.9999) * w_), :3]
    return out_
bcol = colors(body)
def is_beige(c): return c[0] > 0.45 and 0.06 < c[0] - c[2] < 0.5 and c[1] > 0.35 and abs(c[0] - c[1]) < 0.2
zchin = body_z(MANN["chin"]); rh = MANN["r_head"] * kb
n_corps = delete_where(body, lambda v, p: (p.z > zchin - 0.002 and is_beige(bcol[v.index]) and math.hypot(p.x - ab.x, p.y - ab.y) < 2.2 * rh)
                       or (p.z > zchin + 0.004 and math.hypot(p.x - ab.x, p.y - ab.y) < 1.3 * rh))
# petits morceaux du crane restes isoles
bm = bmesh.new(); bm.from_mesh(body.data)
seen = set(); small = []
for v0 in bm.verts:
    if v0.index in seen: continue
    comp = [v0]; seen.add(v0.index); st = [v0]
    while st:
        x = st.pop()
        for e in x.link_edges:
            o = e.other_vert(x)
            if o.index not in seen:
                seen.add(o.index); comp.append(o); st.append(o)
    if len(comp) < 40 and min((body.matrix_world @ c.co).z for c in comp) > zchin - 0.01:
        small += comp
bmesh.ops.delete(bm, geom=small, context='VERTS'); bm.to_mesh(body.data); bm.free(); body.data.update()
n_corps += len(small)

# tete : supprime sous le cou (le cou de la tete s'arrete juste sous le menton, le cou du corps prend le relais)
zc_h = head_z(TETE["cut"]) * k + d.z
n_tete = delete_where(head, lambda v, p: p.z < zc_h)

# texture du corps : le beige mannequin du cou repeint dans la teinte peau du visage (joues)
hcol = colors(head); mwh = head.matrix_world
zb = head_z(TETE["band"]) * k + d.z
samp = [hcol[v.index] for v in head.data.vertices
        if zchin < (mwh @ v.co).z < zb and hcol[v.index][0] > 0.6 and hcol[v.index][0] > hcol[v.index][1] > hcol[v.index][2]
        and 0.08 < hcol[v.index][0] - hcol[v.index][2] < 0.4]
skin = np.median(np.array(samp), 0) if samp else np.array([0.93, 0.78, 0.68])
bimg = mat_image(body); bw, bh = bimg.size
bpx = np.array(bimg.pixels[:], dtype=np.float32).reshape(bh, bw, 4)
buv = body.data.uv_layers[0].data
mw = body.matrix_world
zlo = body_z(MANN["neck_lo"] + 15); rn = 1.8 * MANN["r_neck"] * kb
mask = np.zeros((bh, bw), bool)
nf = 0
for f in body.data.polygons:
    ps = [mw @ body.data.vertices[i].co for i in f.vertices]
    if not all(zlo < p.z < zchin + 0.02 and math.hypot(p.x - ab.x, p.y - ab.y) < (rn if p.z < zchin - 0.01 else 2.2 * rh) for p in ps):
        continue
    nf += 1
    uv = np.array([buv[li].uv[:] for li in f.loop_indices]) * [bw, bh]
    for t in range(1, len(uv) - 1):
        tri = uv[[0, t, t + 1]]
        x0, y0 = np.floor(tri.min(0)).astype(int) - 1; x1, y1 = np.ceil(tri.max(0)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, bw - 1), min(y1, bh - 1)
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax_, ay_), (bx_, by_), (cx_, cy_) = tri
        den = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)
        if abs(den) < 1e-9:
            continue
        l1 = ((by_ - cy_) * (gx - cx_) + (cx_ - bx_) * (gy - cy_)) / den
        l2 = ((cy_ - ay_) * (gx - cx_) + (ax_ - cx_) * (gy - cy_)) / den
        ins = (l1 >= -0.05) & (l2 >= -0.05) & (1 - l1 - l2 >= -0.05)
        mask[y0:y1 + 1, x0:x1 + 1] |= ins
rgb = bpx[..., :3]
beige = (rgb[..., 0] > 0.45) & (rgb[..., 0] - rgb[..., 2] > 0.08) & (rgb[..., 0] - rgb[..., 2] < 0.5)
sel = mask & beige
lum = rgb.mean(2)
ref = float(np.percentile(lum[sel], 70)) if sel.any() else 1.0
rgb[sel] = np.clip(skin[None, :] * np.clip(lum[sel] / ref, 0.8, 1.02)[:, None], 0, 1)
bpx[..., :3] = rgb
bimg.pixels.foreach_set(bpx.ravel())
bimg.update(); bimg.pack()

bpy.ops.wm.save_as_mainfile(filepath=out)

# rendus
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 1024
sc.view_settings.view_transform = 'Standard'
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.75, 0.77, 1)
sun = bpy.data.objects.new("SunG", bpy.data.lights.new("SunG", 'SUN'))
sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("CamG", bpy.data.cameras.new("CamG")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
allc = np.vstack([verts_world(body), verts_world(head)])
mn, mx = allc.min(0), allc.max(0); ctr = Vector((mn + mx) / 2); size = float((mx - mn).max())
ztop = float(mx[2])
rendus = []
for name, dv, sc_, zc in (("face", (0, -1, 0), 1.1, None), ("trois_quarts", (0.7, -0.7, 0.15), 1.1, None),
                          ("dos", (0, 1, 0), 1.1, None),
                          ("buste_face", (0, -1, 0), 0.32, ztop - 0.12 * size),
                          ("buste_34", (0.7, -0.7, 0.1), 0.32, ztop - 0.12 * size),
                          ("buste_profil", (1, 0, 0), 0.32, ztop - 0.12 * size)):
    dv = Vector(dv).normalized()
    c = Vector((ctr.x, ctr.y, zc if zc is not None else ctr.z))
    cam.data.ortho_scale = size * sc_
    cam.location = c + dv * size * 3
    cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"Hero_T05_{name}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

print("@@JSON@@" + json.dumps({"ok": True, "echelle_tete": round(k, 4), "decalage": [round(v, 4) for v in d],
                               "suppr_corps": n_corps, "suppr_tete": n_tete, "faces_cou": nf, "pixels_cou": int(sel.sum()),
                               "peau": [round(float(x), 3) for x in skin], "rendus": len(rendus)}))
