# Hero T06 -- assemblage modulaire : tete T02 (visage projete) dans le col roule du corps T06 (tete de mannequin)
# Usage : run_in_blender.py --blend <SK_Hero_T06_corps_import.blend> t06_01_assemblage_col.py -- <tete_T02_proj.blend> <blend_sortie> <dossier_rendus>
# Reperes mesures sur le maillage (pas a la main) : crane mannequin = sommets beiges du haut ; col = tranche juste sous le crane.
# La jointure est cachee dans le col : le cou de la tete descend a l'interieur, resserre pour ne pas traverser.
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector

tete_blend, out, rdir = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(rdir, exist_ok=True)
TETE = {"band": 375, "chin": 750}      # reperes du portrait hero_tete_input.png
A, TY, TX = 1.02, -28, 15              # recalage t02_01
RS = 1024
R_BAND = 0.62     # bandeau-menton de la tete = R_BAND x hauteur du crane mannequin (valide au plan B)
NECK_IN = 0.55    # longueur du cou de la tete sous le menton, en fraction de bandeau-menton (rentre dans le col)
FIT = 0.85        # cou resserre a 85 % de l'ouverture du col
DROP = float(os.environ.get("HERO_DROP", "0.10"))  # tete enfoncee dans le col (fraction de bandeau-menton) : le col monte jusqu'a la machoire

body = bpy.data.objects["SK_Hero"]; body.name = "SK_Hero_Corps"
with bpy.data.libraries.load(tete_blend) as (src, dst):
    dst.objects = ["SK_Hero"]
head = dst.objects[0]; bpy.context.scene.collection.objects.link(head); head.name = "SK_Hero_Tete"

def verts_world(ob):
    mw = ob.matrix_world
    return np.array([mw @ v.co for v in ob.data.vertices])
def mat_image(ob):
    for m in ob.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and n.inputs["Base Color"].links:
                return n.inputs["Base Color"].links[0].from_node.image
def colors(ob):
    im = mat_image(ob); w_, h_ = im.size
    pxx = np.array(im.pixels[:], dtype=np.float32).reshape(h_, w_, 4)
    uvl = ob.data.uv_layers[0].data
    out_ = np.zeros((len(ob.data.vertices), 3), np.float32)
    for lp in ob.data.loops:
        u, v = uvl[lp.index].uv
        out_[lp.vertex_index] = pxx[int(min(max(v, 0), 0.9999) * h_), int(min(max(u, 0), 0.9999) * w_), :3]
    return out_
def delete_where(ob, pred):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    mw = ob.matrix_world
    dele = [v for v in bm.verts if pred(v, mw @ v.co)]
    bmesh.ops.delete(bm, geom=dele, context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return len(dele)

# --- crane du mannequin : sommets beiges dans le haut du corps
cb = verts_world(body); bcol = colors(body)
H = np.ptp(cb[:, 2]); ztop = cb[:, 2].max()
c = bcol
beige = (c[:, 0] > 0.55) & (c[:, 0] - c[:, 2] > 0.04) & (c[:, 0] - c[:, 2] < 0.35) & (np.abs(c[:, 0] - c[:, 1]) < 0.15) & (c[:, 1] > 0.45)
top = cb[:, 2] > ztop - 0.15 * H
egg = beige & top
# garde la plus grosse grappe autour de l'axe central
xc = np.median(cb[egg, 0]); egg &= np.abs(cb[:, 0] - xc) < 0.06 * H
egg_top = cb[egg, 2].max()
zs = np.sort(cb[egg, 2]); egg_chin = zs[int(0.01 * len(zs))]
egg_h = egg_top - egg_chin
mid = egg & (cb[:, 2] > egg_chin + 0.3 * egg_h) & (cb[:, 2] < egg_chin + 0.6 * egg_h)
axis_egg = Vector(((cb[mid, 0].min() + cb[mid, 0].max()) / 2, (cb[mid, 1].min() + cb[mid, 1].max()) / 2, 0))
half_egg = max(np.ptp(cb[mid, 0]), np.ptp(cb[mid, 1])) / 2
# ouverture du col : tranche juste sous le crane, pres de l'axe
sl = (cb[:, 2] > egg_chin - 0.012 * H) & (cb[:, 2] < egg_chin - 0.004 * H) & \
     (np.hypot(cb[:, 0] - axis_egg.x, cb[:, 1] - axis_egg.y) < 1.2 * half_egg)
col_ax = Vector(((cb[sl, 0].min() + cb[sl, 0].max()) / 2, (cb[sl, 1].min() + cb[sl, 1].max()) / 2, 0))
col_rx, col_ry = np.ptp(cb[sl, 0]) / 2, np.ptp(cb[sl, 1]) / 2

# --- tete : echelle et position (menton sur le bas du crane mannequin, axe du cou sur l'axe du col)
ch = verts_world(head)
cx = (ch[:, 0].min() + ch[:, 0].max()) / 2; cz = (ch[:, 2].min() + ch[:, 2].max()) / 2
OS = max(np.ptp(ch[:, 0]), np.ptp(ch[:, 2])) * 1.05
def head_z(py): return cz - ((py / A + TY) - RS / 2) * OS / RS
span = head_z(TETE["band"]) - head_z(TETE["chin"])
k = R_BAND * egg_h / span
head.scale = [s * k for s in head.scale]
bpy.context.view_layer.update()
ch = verts_world(head)
zchin_h = head_z(TETE["chin"]) * k
nk = (ch[:, 2] < zchin_h - 0.05 * span * k) & (ch[:, 2] > zchin_h - 0.25 * span * k)
nk &= np.abs(ch[:, 0] - np.median(ch[nk, 0])) < 0.3 * span * k
ah = Vector(((ch[nk, 0].min() + ch[nk, 0].max()) / 2, (ch[nk, 1].min() + ch[nk, 1].max()) / 2, 0))
d = Vector((col_ax.x - ah.x, col_ax.y - ah.y, egg_chin - zchin_h - DROP * span * k))
head.location = head.location + d
bpy.context.view_layer.update()

# --- reglage manuel (outil Greffe Heros) : pivot au menton, decalages / inclinaisons / echelle lus dans greffe_hero.json
from mathutils import Matrix, Euler
p0 = Vector((col_ax.x, col_ax.y, egg_chin - DROP * span * k))
GJSON = os.environ.get("HERO_GREFFE_JSON", os.path.join(os.path.dirname(os.path.abspath(__file__)), "greffe_hero.json"))
PREP = os.environ.get("HERO_GREFFE_PREP", "")   # chemin du .blend de l'outil : prepare le fichier puis s'arrete
G = {"lateral_cm": 0.0, "avance_cm": 0.0, "hauteur_cm": 0.0, "echelle": 1.0, "incl_avant_deg": 0.0, "incl_laterale_deg": 0.0}
if not PREP and os.path.exists(GJSON):
    with open(GJSON, encoding="utf-8") as f:
        G.update({kk: float(vv) for kk, vv in json.load(f).items() if kk in G})
CM = H / 178.0   # 1 cm du personnage final (1,78 m) en unites de cette scene
def greffe_matrix(g):
    off = Vector((g["lateral_cm"] * CM, -g["avance_cm"] * CM, g["hauteur_cm"] * CM))
    rot = Euler((math.radians(g["incl_avant_deg"]), math.radians(g["incl_laterale_deg"]), 0), 'XYZ')
    return Matrix.LocRotScale(p0 + off, rot, Vector((g["echelle"],) * 3)) @ Matrix.Translation(-p0)
head.matrix_world = greffe_matrix(G) @ head.matrix_world
bpy.context.view_layer.update()
chin_z = egg_chin + G["hauteur_cm"] * CM   # reference de coupe du cou (comme avant l outil), suit le reglage de hauteur

# --- coupes : crane mannequin (tout au-dessus du col pres de l'axe), cou de la tete sous NECK_IN
# on ne supprime que le crane (beige elargi) et le haut du crane : le col (blanc/sombre) qui remonte derriere la tete reste
cr = bcol
beige_l = (cr[:, 0] > 0.45) & (cr[:, 0] - cr[:, 2] > 0.02) & (np.abs(cr[:, 0] - cr[:, 1]) < 0.2) & (cr[:, 1] > 0.35)
crane_idx = set(np.nonzero(beige_l | (cb[:, 2] > egg_chin + 0.45 * egg_h))[0].tolist())
n_corps = delete_where(body, lambda v, p: v.index in crane_idx and p.z > egg_chin - 0.002 * H and math.hypot(p.x - axis_egg.x, p.y - axis_egg.y) < 1.15 * half_egg)
zcut = chin_z - NECK_IN * span * k * G["echelle"]
n_tete = delete_where(head, lambda v, p: p.z < zcut)
if PREP:
    # fichier de l'outil : tete coupee mais non resserree, parentee a un pivot au menton (meme repere que greffe_matrix)
    piv = bpy.data.objects.new("Greffe_Pivot", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.empty_display_type = 'SPHERE'; piv.empty_display_size = 0.01 * H
    piv.location = p0
    bpy.context.view_layer.update()
    head.parent = piv
    head.matrix_parent_inverse = piv.matrix_world.inverted()
    piv["p0"] = [float(v) for v in p0]; piv["cm"] = float(CM)
    bpy.ops.wm.save_as_mainfile(filepath=PREP)
    print("@@JSON@@" + json.dumps({"ok": True, "outil": PREP, "pivot": [float(v) for v in p0], "cm": float(CM)}))
    sys.exit(0)
# cou de la tete resserre dans l'ouverture du col (ellipse a FIT), progressivement sous le menton
mwh = head.matrix_world; imw = mwh.inverted()
z_start = egg_chin - 0.03 * span * k   # resserrage seulement sous le bord du col
for v in head.data.vertices:
    p = mwh @ v.co
    if p.z < z_start:
        dx, dy = p.x - col_ax.x, p.y - col_ax.y
        e = math.hypot(dx / (FIT * col_rx), dy / (FIT * col_ry))
        t = min(1.0, (z_start - p.z) / (0.06 * span * k))
        if e > 1:
            f = 1 + (1 / e - 1) * t
            v.co = imw @ Vector((col_ax.x + dx * f, col_ax.y + dy * f, p.z))
head.data.update()

# reperes pour le squelette (t07_02) : hauteur reelle du menton en fraction de la hauteur totale (t07_01 remet a 1,78 m, sol a 0)
zz = np.concatenate([verts_world(body)[:, 2], verts_world(head)[:, 2]])
menton = p0.z + G["hauteur_cm"] * CM
with open(os.path.join(os.path.dirname(out), "SK_Hero_reperes.json"), "w", encoding="utf-8") as f:
    json.dump({"menton_ratio": float((menton - zz.min()) / np.ptp(zz))}, f)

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
zt = float(mx[2])
rendus = []
for name, dv, sc_, zc in (("face", (0, -1, 0), 1.1, None), ("trois_quarts", (0.7, -0.7, 0.15), 1.1, None),
                          ("dos", (0, 1, 0), 1.1, None),
                          ("buste_face", (0, -1, 0), 0.32, zt - 0.12 * size),
                          ("buste_34", (0.7, -0.7, 0.1), 0.32, zt - 0.12 * size),
                          ("buste_profil", (1, 0, 0), 0.32, zt - 0.12 * size)):
    dv = Vector(dv).normalized()
    c3 = Vector((ctr.x, ctr.y, zc if zc is not None else ctr.z))
    cam.data.ortho_scale = size * sc_
    cam.location = c3 + dv * size * 3
    cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(rdir, f"Hero_T06_{name}.png")
    bpy.ops.render.render(write_still=True)
    rendus.append(sc.render.filepath)

print("@@JSON@@" + json.dumps({"ok": True, "crane_h": round(float(egg_h), 4), "sommets_crane": int(egg.sum()),
                               "col_r": [round(float(col_rx), 4), round(float(col_ry), 4)], "echelle_tete": round(float(k), 4),
                               "decalage": [round(float(v), 4) for v in d], "suppr_corps": n_corps, "suppr_tete": n_tete,
                               "rendus": len(rendus)}))
