# Hero T07 etape 2 -- squelette aux noms du Mannequin UE5 (retarget automatique depuis Manny), articulations
# placees d'apres la geometrie du low en T-pose (face -Y, gauche du perso = +X, sol z=0).
#   Mesures : ligne des bras (centroides), largeur du torse sous l'aisselle, menton (sommets couleur peau), pieds.
#   Pas de doigts (mains = un os) : le retarget UE accepte une chaine absente.
# Usage : run_in_blender.py --blend SK_Hero_T07_01_clean.blend t07_02_squelette.py -- <blend_sortie>
import bpy, json, os, sys
import numpy as np
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Hero"]
C = np.array([v.co[:] for v in lo.data.vertices])
H = C[:, 2].max()
rep = {}

# couleur de base par sommet (pour trouver le menton)
img = next(n for n in lo.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE').image
w_, h_ = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(h_, w_, 4)
col = np.zeros((len(C), 3), np.float32)
uvl = lo.data.uv_layers[0].data
for lp in lo.data.loops:
    u, v = uvl[lp.index].uv
    col[lp.vertex_index] = px[int(min(max(v, 0), .9999) * h_), int(min(max(u, 0), .9999) * w_), :3]

def cen(m):
    s = C[m]
    return Vector(((s[:, 0].min() + s[:, 0].max()) / 2, (s[:, 1].min() + s[:, 1].max()) / 2, (s[:, 2].min() + s[:, 2].max()) / 2))

# --- bras : ligne des bras (z, y) mesuree loin du torse
xt = C[:, 0].max()
far = np.abs(C[:, 0]) > 0.6 * xt
za = float(np.median(C[far, 2])); ya = float(np.median(C[far, 1]))
# torse : demi-largeur juste sous l'aisselle
sl = (np.abs(C[:, 2] - (za - 0.12)) < 0.01)
xs = np.sort(np.abs(C[sl, 0]))
torse = float(xs[int(0.97 * len(xs))])
sh_x = 0.95 * torse   # pivot sous l'epaulette (0.80 tirait les epaules vers le bas en jeu)
wr_x = xt - 0.105 * H
el_x = sh_x + 0.50 * (wr_x - sh_x)
def arm_pt(x):
    m = (np.abs(np.abs(C[:, 0]) - x) < 0.012) & (np.abs(C[:, 2] - za) < 0.12)
    s = C[m]
    return float((s[:, 1].min() + s[:, 1].max()) / 2), float((s[:, 2].min() + s[:, 2].max()) / 2)
# --- menton : sommet peau le plus bas pres de l'axe, au-dessus de la ligne des bras
skin = (col[:, 0] > 0.6) & (col[:, 0] > col[:, 1]) & (col[:, 1] > col[:, 2]) & ((col[:, 0] - col[:, 2]) > 0.1) & ((col[:, 0] - col[:, 2]) < 0.45)
mchin = skin & (np.abs(C[:, 0]) < 0.08) & (C[:, 2] > za)
zchin = float(np.percentile(C[mchin, 2], 2)) if mchin.sum() > 20 else za + 0.08
# --- jambes
def leg_pt(z, side):
    m = (np.abs(C[:, 2] - z) < 0.015) & (C[:, 0] * side > 0.01) & (np.abs(C[:, 0]) < 0.3)
    return cen(m)
zhip = 0.515 * H; zknee = 0.285 * H; zank = 0.055 * H
pied = (C[:, 2] < 0.06)
rep["mesures"] = {"H": round(H, 3), "bras_z": round(za, 3), "torse_demi": round(torse, 3), "menton_z": round(zchin, 3),
                  "epaule_x": round(sh_x, 3), "coude_x": round(el_x, 3), "poignet_x": round(wr_x, 3)}

# repere exact ecrit par l'assemblage (t06_01) : prioritaire, le cou de la tete cache dans le col fausse la detection par la couleur
_rep = os.path.join(os.path.dirname(bpy.data.filepath), "SK_Hero_reperes.json")
if os.path.exists(_rep):
    with open(_rep, encoding="utf-8") as _f:
        _r = json.load(_f)
    zchin = float(_r["menton_ratio"]) * (H - C[:, 2].min()) + C[:, 2].min()
    if "epaule_x" in _r:   # veste / epaulettes qui faussent la mesure du torse (modele Rodin, 22/12)
        sh_x = float(_r["epaule_x"])
        el_x = sh_x + 0.50 * (wr_x - sh_x)
        rep["mesures"].update(epaule_x=round(sh_x, 3), coude_x=round(el_x, 3))
    rep["menton_source"] = "reperes"
bras_zs = None
if os.path.exists(_rep) and "bras_zs" in _r:   # bras tombants (A-pose) : hauteurs cou, epaule, coude, poignet donnees (01/01/27)
    za, *bras_zs = _r["bras_zs"]
if os.path.exists(_rep) and "poignet_x" in _r:   # poignet donne (mains longues, 01/01/27)
    wr_x = float(_r["poignet_x"]); el_x = sh_x + 0.50 * (wr_x - sh_x)
arm_ob = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature"))
bpy.context.scene.collection.objects.link(arm_ob)
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm_ob; arm_ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_ob.data.edit_bones
def bone(name, h, t, parent=None, up=(0, -1, 0), deform=True, connect=False):
    b = eb.new(name); b.head = Vector(h); b.tail = Vector(t)
    b.align_roll(Vector(up))
    if parent: b.parent = eb[parent]; b.use_connect = connect
    b.use_deform = deform
    return b

yc = float(np.median(C[(C[:, 2] > zhip) & (C[:, 2] < za) & (np.abs(C[:, 0]) < 0.1), 1]))
ycou = yc
if os.path.exists(_rep) and _r.get("axe_centre"):   # axe au milieu du volume (la mediane des sommets tirait vers l'avant, 22/12)
    def milieu_y(m):
        a, b = np.percentile(C[m, 1], [2, 98])
        return float((a + b) / 2)
    ax = np.abs(C[:, 0]) < 0.08
    yc = milieu_y(ax & (C[:, 2] > zhip) & (C[:, 2] < za - 0.08))
    ycou = milieu_y(ax & (np.abs(C[:, 2] - (zchin - 0.01)) < 0.03))
    rep["mesures"].update(axe_y=round(yc, 3), cou_y=round(ycou, 3))
hipL = leg_pt(zhip, 1); hipR = leg_pt(zhip, -1)
zpel = zhip + 0.04
bone("root", (0, 0, 0), (0, 0.15, 0), up=(0, 0, 1), deform=False)
bone("pelvis", (0, yc, zpel), (0, yc, zpel + 0.08), "root")
# colonne : pelvis -> base du cou, 5 segments
zneck0 = za + 0.03
zs = np.linspace(zpel + 0.08, zneck0, 6)
prev = "pelvis"
for i in range(5):
    n = f"spine_0{i + 1}"
    bone(n, (0, yc, zs[i]), (0, yc, zs[i + 1]), prev, connect=(i > 0)); prev = n
zhead = zchin - 0.01
ymid = (yc + ycou) / 2
bone("neck_01", (0, yc, zneck0), (0, ymid, zneck0 + 0.5 * (zhead - zneck0)), "spine_05")
bone("neck_02", (0, ymid, zneck0 + 0.5 * (zhead - zneck0)), (0, ycou, zhead), "neck_01", connect=True)
bone("head", (0, ycou, zhead), (0, ycou, H), "neck_02", connect=True)
for side, sfx in ((1, "l"), (-1, "r")):
    ys, zsh = arm_pt(sh_x); ye, ze = arm_pt(el_x); yw, zw = arm_pt(wr_x)
    if bras_zs: zsh, ze, zw = bras_zs
    ye += 0.01   # coude legerement en arriere : plan de flexion
    bone(f"clavicle_{sfx}", (side * 0.03, yc - 0.02, zsh - 0.01), (side * sh_x, ys, zsh), "spine_05", up=(0, 0, 1))
    bone(f"upperarm_{sfx}", (side * sh_x, ys, zsh), (side * el_x, ye, ze), f"clavicle_{sfx}", up=(0, 0, 1), connect=True)
    bone(f"lowerarm_{sfx}", (side * el_x, ye, ze), (side * wr_x, yw, zw), f"upperarm_{sfx}", up=(0, 0, 1), connect=True)
    bone(f"hand_{sfx}", (side * wr_x, yw, zw), (side * (wr_x + 0.09), yw, zw), f"lowerarm_{sfx}", up=(0, 0, 1), connect=True)
    hp = hipL if side > 0 else hipR
    kn = leg_pt(zknee, side); an = leg_pt(zank, side)
    kn.y -= 0.015   # genou legerement en avant : plan de flexion
    fm = pied & (C[:, 0] * side > 0.01)
    fy0 = float(C[fm, 1].min()); fy1 = float(C[fm, 1].max())
    ball = Vector((an.x, fy0 + 0.30 * (fy1 - fy0), 0.02))
    toe = Vector((an.x, fy0, 0.02))
    bone(f"thigh_{sfx}", (hp.x, yc, zhip), (kn.x, kn.y, zknee), "pelvis")
    bone(f"calf_{sfx}", (kn.x, kn.y, zknee), (an.x, an.y, zank), f"thigh_{sfx}", connect=True)
    bone(f"foot_{sfx}", (an.x, an.y, zank), ball[:], f"calf_{sfx}", up=(0, 0, 1), connect=True)
    bone(f"ball_{sfx}", ball[:], toe[:], f"foot_{sfx}", up=(0, 0, 1), connect=True)
bpy.ops.object.mode_set(mode='OBJECT')
arm_ob.show_in_front = True
rep["os"] = [b.name for b in arm_ob.data.bones]
bpy.ops.wm.save_as_mainfile(filepath=out)
rep["ok"] = True
print("@@JSON@@" + json.dumps(rep))
