# Hero T03 -- greffe de la tete T02 (visage projete) sur le corps T01
# Usage : run_in_blender.py --blend <corps_T01.blend> t03_01_greffe_tete.py -- <tete_T02.blend> <front_input.png> <blend_sortie> <dossier_rendus>
# Calage par reperes releves a la main dans les deux images d'entree de TRELLIS :
#   corps (hero_front_input.png, 1024) : centre bandeau y=103, menton y=167, axe du visage x=497
#   tete  (hero_tete_input.png, 1024)  : centre bandeau y=375, menton y=750, axe du visage x=514
# Corps : image -> maillage par la boite englobante du sujet. Tete : par le recalage de t02_01 (echelle A, decalage TX/TY).
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector

tete_blend, front_png, out, rdir = sys.argv[sys.argv.index("--") + 1:][:4]
os.makedirs(rdir, exist_ok=True)
CORPS = {"band": 103, "chin": 167, "x": 497, "cut": 168, "cut_rx": 90}
TETE = {"band": 375, "chin": 750, "x": 514, "cut": 880, "taper0": 785, "taper_min": 0.62}
A, TY, TX = 1.02, -28, 15          # recalage mesure par t02_01_projection_visage.py
RS = 1024

body = bpy.data.objects["SK_Hero"]
body.name = "SK_Hero_Corps"
with bpy.data.libraries.load(tete_blend) as (src, dst):
    dst.objects = ["SK_Hero"]
head = dst.objects[0]
bpy.context.scene.collection.objects.link(head)
head.name = "SK_Hero_Tete"

def verts_world(ob):
    mw = ob.matrix_world
    return np.array([mw @ v.co for v in ob.data.vertices])

# --- corps : pixels -> monde par la boite du sujet
img = bpy.data.images.load(front_png)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1, :, :3]
subj = np.abs(px - px[10, 10]).sum(2) > 0.12
ys, xs = np.where(subj)
cb = verts_world(body)
kb = (cb[:, 2].max() - cb[:, 2].min()) / (ys.max() - ys.min())
def body_z(py): return cb[:, 2].max() - (py - ys.min()) * kb
def body_x(pxl): return (cb[:, 0].min() + cb[:, 0].max()) / 2 + (pxl - (xs.min() + xs.max()) / 2) * kb

# --- tete : pixels du portrait -> monde (meme calcul que t02_01)
ch = verts_world(head)
cx = (ch[:, 0].min() + ch[:, 0].max()) / 2; cz = (ch[:, 2].min() + ch[:, 2].max()) / 2
OS = max(np.ptp(ch[:, 0]), np.ptp(ch[:, 2])) * 1.05
def head_z(py): return cz - ((py / A + TY) - RS / 2) * OS / RS
def head_x(pxl): return cx + ((pxl / A + TX) - RS / 2) * OS / RS

# --- echelle et position de la tete
BOOST = 1.15   # tete agrandie par rapport aux reperes de la fiche (retour Nico : trop petite)
k = BOOST * (body_z(CORPS["band"]) - body_z(CORPS["chin"])) / (head_z(TETE["band"]) - head_z(TETE["chin"]))
head.scale = [s * k for s in head.scale]
bpy.context.view_layer.update()
ch = verts_world(head)
def axis(c, z0, z1, x0=None, r=None):
    m = (c[:, 2] >= min(z0, z1)) & (c[:, 2] <= max(z0, z1))
    if x0 is not None: m &= np.abs(c[:, 0] - x0) < r
    sl = c[m]
    return Vector(((sl[:, 0].min() + sl[:, 0].max()) / 2, (sl[:, 1].min() + sl[:, 1].max()) / 2, 0)), int(m.sum())
# axe du cou de la tete (sous le menton) et axe du col roule du corps : x et y alignes ; hauteur : menton sur menton
ah, nh = axis(ch, head_z(TETE["chin"] + 15) * k, head_z(TETE["taper0"]) * k)
ab, nb_ = axis(cb, body_z(172), body_z(186), body_x(CORPS["x"]), 32 * kb)
d = Vector((ab.x - ah.x, ab.y - ah.y, body_z(CORPS["chin"]) - head_z(TETE["chin"]) * k))
head.location = head.location + d
bpy.context.view_layer.update()

# --- coupes du corps : ancienne tete (cheveux + visage) au-dessus du menton, puis peau restante (bas du visage, cou)
import bmesh
def delete_where(ob, pred):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    mw = ob.matrix_world
    dele = [v for v in bm.verts if pred(v, mw @ v.co)]
    bmesh.ops.delete(bm, geom=dele, context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return len(dele)
zc_b = body_z(CORPS["cut"]); xc_b = body_x(CORPS["x"]); rx_b = CORPS["cut_rx"] * kb
n_corps = delete_where(body, lambda v, p: (p.z > zc_b and abs(p.x - xc_b) < rx_b) or p.z > body_z(CORPS["band"]))
# couleur de base du corps lue dans sa texture, par sommet
bimg = next(n for n in body.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].links[0].from_node.image
bw, bh = bimg.size
bpx = np.array(bimg.pixels[:], dtype=np.float32).reshape(bh, bw, 4)
uvl = body.data.uv_layers[0].data
vuv = {}
for lp in body.data.loops:
    vuv.setdefault(lp.vertex_index, uvl[lp.index].uv[:])
def skin(vi):
    u, v = vuv.get(vi, (0, 0))
    c = bpx[int(min(max(v, 0), 0.9999) * bh), int(min(max(u, 0), 0.9999) * bw), :3]
    return c[0] > c[1] > c[2] and c[0] > 0.35 and 0.08 < c[0] - c[2] < 0.45 and c[1] > 0.22
zskin = body_z(196)
n_peau = delete_where(body, lambda v, p: p.z > zskin and abs(p.x - xc_b) < 60 * kb and skin(v.index))
n_corps += n_peau
# cou de la tete resserre en cone sous taper0 pour rentrer dans le col roule
z0t = head_z(TETE["taper0"]) * k + d.z; z1t = head_z(TETE["cut"]) * k + d.z
mwh = head.matrix_world; imw = mwh.inverted()
neck = [(v, mwh @ v.co) for v in head.data.vertices]
band = np.array([p for v, p in neck if z1t <= p.z <= z0t])
axc = Vector((band[:, 0].mean(), band[:, 1].mean(), 0)) if len(band) else Vector()
for v, p in neck:
    if p.z < z0t:
        t = min(1.0, (z0t - p.z) / (z0t - z1t))
        f = 1 - (1 - TETE["taper_min"]) * t
        q = Vector((axc.x + (p.x - axc.x) * f, axc.y + (p.y - axc.y) * f, p.z))
        v.co = imw @ q
head.data.update()
zc_h = head_z(TETE["cut"]) * k + d.z
n_tete = delete_where(head, lambda v, p: p.z < zc_h)

bpy.ops.wm.save_as_mainfile(filepath=out)

# --- rendus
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
                          ("profil", (1, 0, 0), 1.1, None), ("dos", (0, 1, 0), 1.1, None),
                          ("buste_face", (0, -1, 0), 0.32, ztop - 0.12 * size),
                          ("buste_34", (0.7, -0.7, 0.1), 0.32, ztop - 0.12 * size),
                          ("buste_profil", (1, 0, 0), 0.32, ztop - 0.12 * size)):
    dv = Vector(dv).normalized()
    c = Vector((ctr.x, ctr.y, zc if zc is not None else ctr.z))
    cam.data.ortho_scale = size * sc_
    cam.location = c + dv * size * 3
    cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"Hero_T03_{name}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

print("@@JSON@@" + json.dumps({"ok": True, "echelle_tete": round(k, 4), "decalage": [round(v, 4) for v in d],
                               "suppr_corps": n_corps, "suppr_peau": n_peau, "boost": BOOST, "suppr_tete": n_tete,
                               "faces_corps": len(body.data.polygons), "faces_tete": len(head.data.polygons),
                               "rendus": rendus}))
