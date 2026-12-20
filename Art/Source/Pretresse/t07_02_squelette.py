# Pretresse T07 etape 2 (adapte du Hero ; jupe longue : jambes placees par proportions, menton fixe a 0,83 H) -- squelette aux noms du Mannequin UE5 (retarget automatique depuis Manny), articulations
# placees d'apres la geometrie du low en T-pose (face -Y, gauche du perso = +X, sol z=0).
#   Mesures : ligne des bras (centroides), largeur du torse sous l'aisselle, menton (sommets couleur peau), pieds.
#   Pas de doigts (mains = un os) : le retarget UE accepte une chaine absente.
# Usage : run_in_blender.py --blend SK_Pretresse_T07_01_clean.blend t07_02_squelette.py -- <blend_sortie>
import bpy, json, os, sys
import numpy as np
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Pretresse"]
C = np.array([v.co[:] for v in lo.data.vertices])
H = C[:, 2].max()
rep = {}

def cen(m):
    s = C[m]
    return Vector(((s[:, 0].min() + s[:, 0].max()) / 2, (s[:, 1].min() + s[:, 1].max()) / 2, (s[:, 2].min() + s[:, 2].max()) / 2))

# --- bras : ligne des bras (z, y) mesuree loin du torse
hi_ = C[:, 2] > 0.6 * H   # la jupe evasee a la meme largeur que les bras : on ne mesure que le haut du corps
xt = C[hi_, 0].max()
far = hi_ & (np.abs(C[:, 0]) > 0.6 * xt)
za = float(np.median(C[far, 2])); ya = float(np.median(C[far, 1]))
# torse : demi-largeur juste sous l'aisselle
sl = (np.abs(C[:, 2] - (za - 0.12)) < 0.01)
xs = np.sort(np.abs(C[sl, 0]))
torse = float(xs[int(0.97 * len(xs))])
sh_x = 0.95 * torse   # pivot sous l'epaulette (0.80 tirait les epaules vers le bas en jeu)
wr_x = xt - 0.06 * H
el_x = sh_x + 0.50 * (wr_x - sh_x)
def arm_pt(x):
    m = (np.abs(np.abs(C[:, 0]) - x) < 0.012) & (np.abs(C[:, 2] - za) < 0.12)
    s = C[m]
    return float((s[:, 1].min() + s[:, 1].max()) / 2), float((s[:, 2].min() + s[:, 2].max()) / 2)
zchin = 0.83 * H
# --- jambes
def leg_pt(z, side):
    return Vector((side * 0.055 * H, float(np.median(C[(C[:, 2] > 0.5 * H) & (C[:, 2] < 0.8 * H) & (np.abs(C[:, 0]) < 0.1), 1])), z))
zhip = 0.515 * H; zknee = 0.285 * H; zank = 0.055 * H
pied = None
rep["mesures"] = {"H": round(H, 3), "bras_z": round(za, 3), "torse_demi": round(torse, 3), "menton_z": round(zchin, 3),
                  "epaule_x": round(sh_x, 3), "coude_x": round(el_x, 3), "poignet_x": round(wr_x, 3)}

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
bone("neck_01", (0, yc, zneck0), (0, yc, zneck0 + 0.5 * (zhead - zneck0)), "spine_05")
bone("neck_02", (0, yc, zneck0 + 0.5 * (zhead - zneck0)), (0, yc, zhead), "neck_01", connect=True)
bone("head", (0, yc, zhead), (0, yc, H), "neck_02", connect=True)
for side, sfx in ((1, "l"), (-1, "r")):
    ys, zsh = arm_pt(sh_x); ye, ze = arm_pt(el_x); yw, zw = arm_pt(wr_x)
    ye += 0.01   # coude legerement en arriere : plan de flexion
    bone(f"clavicle_{sfx}", (side * 0.03, yc - 0.02, zsh - 0.01), (side * sh_x, ys, zsh), "spine_05", up=(0, 0, 1))
    bone(f"upperarm_{sfx}", (side * sh_x, ys, zsh), (side * el_x, ye, ze), f"clavicle_{sfx}", up=(0, 0, 1), connect=True)
    bone(f"lowerarm_{sfx}", (side * el_x, ye, ze), (side * wr_x, yw, zw), f"upperarm_{sfx}", up=(0, 0, 1), connect=True)
    bone(f"hand_{sfx}", (side * wr_x, yw, zw), (side * (wr_x + 0.09), yw, zw), f"lowerarm_{sfx}", up=(0, 0, 1), connect=True)
    hp = hipL if side > 0 else hipR
    kn = leg_pt(zknee, side); an = leg_pt(zank, side)
    kn.y -= 0.015   # genou legerement en avant : plan de flexion
    ball = Vector((an.x, yc - 0.10, 0.02)); toe = Vector((an.x, yc - 0.17, 0.02))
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
