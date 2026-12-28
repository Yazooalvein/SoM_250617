# Lot 3 : squelette, skin, accessoires (ailes de la fee, marteau du nain) et animations des personnages des scenes muettes.
# Maillages en pose en T (lot3_prep.py). Convention : le personnage regarde -Y, +Z haut, +X = sa gauche.
# Usage : run_in_blender.py --blend SK_<N>_T05_final.blend lot3_rig.py -- <N> <sortie.blend> <dossier_export>
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Quaternion

N, out, exp = sys.argv[sys.argv.index("--") + 1:][:3]
ROOT = "C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Source/"
me_obj = bpy.data.objects["SK_" + N]
for o in [o for o in bpy.data.objects if o != me_obj]:
    bpy.data.objects.remove(o, do_unlink=True)
FEE = N == "Fee"
V = Vector
Y0 = -0.03 if FEE else 0.0
# bras horizontal : x epaule, coude, poignet, bout ; hauteur et profondeur ; demi-largeurs des fondus
BX, BZ, BY, FONDU = ((.032, .079, .119, .148), .30, -.031, (.010, .008, .005)) if FEE else ((.20, .345, .465, .60), .645, -.015, (.045, .035, .012))

# ---------------------------------------------------------------- os : nom, tete, queue, parent, rayon
B = []


def os_(nom, h, t, parent, rayon=0.0):
    B.append((nom, V(h), V(t), parent, rayon))


P = lambda x, z, dy=0.0: (x, Y0 + dy, z)
if FEE:
    os_("pelvis", P(0, .185), P(0, .22), "root", .035)
    os_("spine", P(0, .22), P(0, .26), "pelvis", .022)
    os_("chest", P(0, .26), P(0, .31), "spine", .028)
    os_("head", P(0, .316), P(0, .385), "chest", .034)
else:
    os_("pelvis", P(0, .30), P(0, .42), "root", .15)
    os_("spine", P(0, .42), P(0, .55), "pelvis", .18)
    os_("chest", P(0, .55), P(0, .70), "spine", .18)
    os_("head", P(0, .72), P(0, .97), "chest", .17)
for s, c in ((1, "l"), (-1, "r")):
    A = [(s * x, BY, BZ) for x in BX]
    os_("upperarm_" + c, A[0], A[1], "chest")
    os_("forearm_" + c, A[1], A[2], "upperarm_" + c)
    os_("hand_" + c, A[2], A[3], "forearm_" + c)
    if FEE:
        os_("thigh_" + c, P(s * .014, .185), P(s * .012, .108), "pelvis", .012)
        os_("shin_" + c, P(s * .012, .108), P(s * .011, .025), "thigh_" + c, .009)
        os_("foot_" + c, P(s * .011, .025), P(s * .011, .0, -.025), "shin_" + c, .012)
        os_("wing_" + c, (s * .012, .03, .285), (s * .12, .06, .325), "chest")
    else:
        os_("thigh_" + c, P(s * .11, .30), P(s * .14, .18), "pelvis", .09)
        os_("shin_" + c, P(s * .14, .18), P(s * .165, .09), "thigh_" + c, .075)
        os_("foot_" + c, P(s * .165, .09), P(s * .18, .02, -.11), "shin_" + c, .08)
if FEE:
    os_("hair1", (0, .0, .345), (0, .035, .265), "head", .035)
    os_("hair2", (0, .035, .265), (0, .055, .17), "hair1", .04)
    os_("hair3", (0, .055, .17), (0, .065, .05), "hair2", .045)

arm_data = bpy.data.armatures.new("SKEL_" + N)
arm = bpy.data.objects.new("Armature", arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
r = arm_data.edit_bones.new("root"); r.head = (0, 0, 0); r.tail = (0, 0, .03 if FEE else .1); r.use_deform = False
for nom, h, t, parent, _ in B:
    b = arm_data.edit_bones.new(nom); b.head = h; b.tail = t; b.roll = 0
    b.parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- skin
me = me_obj.data
co = np.array([v.co[:] for v in me.vertices])
noms = [b[0] for b in B]
I = {n: i for i, n in enumerate(noms)}
W = np.zeros((len(co), len(B)))
x, y, z = co[:, 0], co[:, 1], co[:, 2]
ax = np.abs(x)

# les sommets des bras, et eux seuls, suivent les os des bras
if FEE:
    bras = (ax > BX[0] - FONDU[0]) & (z > np.where(ax < .06, .278, .27)) & (z < .33) & ((y < -.008) | (ax > .07))
else:
    bras = (ax > BX[0] - FONDU[0]) & (z > np.where(ax < .30, .53, .48)) & (z < .76)
peau = np.ones(len(co), bool)
if FEE:  # couleur de la texture au sommet : les jambes nues ne doivent pas entrainer les feuilles
    bc = bpy.data.images.load("C:/AI/Blender/Fee/textures/T_Fee_BC.png", check_existing=False)
    tw, th = bc.size
    tx = np.array(bc.pixels[:], dtype=np.float32).reshape(th, tw, 4)
    coul = np.zeros((len(co), 3))
    for l in me.loops:
        u = me.uv_layers.active.data[l.index].uv
        coul[l.vertex_index] = tx[min(int(u[1] * th), th - 1), min(int(u[0] * tw), tw - 1), :3]
    peau = (coul[:, 0] > coul[:, 1] * 1.02) & (coul[:, 0] > coul[:, 2])

jambes = []
feuille = np.zeros(len(co), bool)
if FEE:  # vert soutenu : la robe (les cheveux sont vert tres pale)
    feuille = (coul[:, 1] > coul[:, 0] * 1.08) & (coul[:, 1] - coul[:, 2] > .08) & (coul[:, 0] < .6)
for i, (nom, h, t, _, rayon) in enumerate(B):
    membre = nom.split("_")[0]
    if membre in ("wing", "upperarm", "forearm", "hand"):
        continue
    a, d = np.array(h), np.array(t - h)
    k = np.clip(((co - a) @ d) / (d @ d), 0, 1)
    dist = np.linalg.norm(co - a - k[:, None] * d, axis=1)
    w = (np.maximum(dist - rayon, 0) + (.002 if FEE else .008)) ** -4
    s = 1 if nom.endswith("_l") else -1
    if membre in ("thigh", "shin", "foot"):
        jambes.append(i)
        w *= (x * s > 0) & (z < (.19 if FEE else .31))
        if FEE:
            w *= (ax < .032) & (y < Y0 + .03) & peau
    elif nom.startswith("hair"):
        w *= ~peau & ~feuille & (z < .37) & ((y > -.008) | ((ax > .045) & (z < .27)))
    W[:, i] = w
if not FEE:  # casque, cornes et visage : rigides
    haut = (z > .74) & ~bras
    W[haut] = 0; W[haut, I["head"]] = 1
vide = W.sum(1) <= 0
W[vide, I["head" if FEE else "pelvis"]] = 1
W /= W.sum(1)[:, None]
E = np.array([e.vertices[:] for e in me.edges])
deg = np.zeros(len(co)); np.add.at(deg, E[:, 0], 1); np.add.at(deg, E[:, 1], 1)
for _ in range(5):
    S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]])
    W = .5 * W + .5 * S / np.maximum(deg, 1)[:, None]
    if FEE:
        W[np.ix_(~peau & (z < .19), jambes)] = 0
W /= np.maximum(W.sum(1), 1e-9)[:, None]


def marche(v, centre, demi):
    t = np.clip((v - (centre - demi)) / (2 * demi), 0, 1)
    return t * t * (3 - 2 * t)


ep, co_, po = (marche(ax, BX[j], FONDU[j]) for j in range(3))
for s, c in ((1, "l"), (-1, "r")):
    m = bras & (x * s > 0)
    W[m] *= (1 - ep[m])[:, None]
    W[m, I["upperarm_" + c]] = ep[m] * (1 - co_[m])
    W[m, I["forearm_" + c]] = ep[m] * co_[m] * (1 - po[m])
    W[m, I["hand_" + c]] = ep[m] * co_[m] * po[m]
for i in range(len(co)):
    top = np.argsort(W[i])[::-1][:4]
    W[i, [j for j in range(len(B)) if j not in top]] = 0
W /= W.sum(1)[:, None]
for i, nom in enumerate(noms):
    g = me_obj.vertex_groups.get(nom) or me_obj.vertex_groups.new(name=nom)
    for vi in np.nonzero(W[:, i] > .001)[0]:
        g.add([int(vi)], float(W[vi, i]), "REPLACE")

rapport = {"os": len(B) + 1, "sommets_bras": int(bras.sum())}

# ---------------------------------------------------------------- poses et animations
bpy.context.scene.render.fps = 30
for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"
AXES = {"x": V((1, 0, 0)), "y": V((0, 1, 0)), "z": V((0, 0, 1))}


def appliquer(d):
    """d : {os: {"x"|"y"|"z": degres, "move": metres}} ou, pour les bras, {"d": direction voulue (repere du torse),
    "vrille": degres autour de l'os}."""
    chaine = {}
    for pb in arm.pose.bones:          # les parents precedent les enfants
        repos = pb.bone.matrix_local.to_quaternion()
        v = d.get(pb.name, {})
        q = Quaternion()
        if pb.name.split("_")[0] in ("upperarm", "forearm", "hand"):
            base = chaine.get(pb.parent.name, Quaternion())
            axe0 = (pb.bone.tail_local - pb.bone.head_local).normalized()
            if "d" in v:
                q = axe0.rotation_difference(base.inverted() @ V(v["d"]).normalized())
            if "vrille" in v:
                q = q @ Quaternion(axe0, math.radians(v["vrille"]))
            chaine[pb.name] = base @ q
        for k in "xyz":
            if k in v:
                q = Quaternion(AXES[k], math.radians(v[k])) @ q
        pb.rotation_quaternion = repos.inverted() @ q @ repos
        pb.location = repos.inverted() @ V(v.get("move", (0, 0, 0)))


sin = lambda t, k=1, ph=0.0: math.sin(2 * math.pi * (k * t + ph))
doux = lambda t: t * t * (3 - 2 * t)


def cles(t, pts):
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * doux((t - t0) / (t1 - t0))
    return pts[-1][1]


def cles_d(t, pts):
    return tuple(cles(t, [(k, v[i]) for k, v in pts]) for i in range(3))


def paire(upper, fore, hand=None, vrille=0):
    """Bras gauche donne ; le droit est son miroir."""
    d = {}
    for s, c in ((1, "l"), (-1, "r")):
        m = lambda v: (s * v[0], v[1], v[2])
        d["upperarm_" + c] = {"d": m(upper)}
        d["forearm_" + c] = {"d": m(fore), "vrille": s * vrille / 2}
        d["hand_" + c] = {"d": m(hand or fore), "vrille": s * vrille / 2}
    return d


if FEE:
    def vol(t):
        b = sin(t, 6) * 32
        s = sin(t)
        p = paire((.5, .02, -.86 + .08 * s), (.55, -.2 - .06 * sin(t, 1, -.15), -.8), (.55, -.25, -.75 + .12 * sin(t, 1, -.3)))
        p.update({"pelvis": {"move": (0, 0, .012 * s), "x": 3 * sin(t, 1, .2)},
                  "chest": {"x": -3 * sin(t, 1, .1)}, "head": {"x": 3 * sin(t, 1, .35), "z": 5 * sin(t, 1, .1)},
                  "wing_l": {"z": b}, "wing_r": {"z": -b},
                  "thigh_l": {"x": -14 - 3 * s}, "shin_l": {"x": 26 + 5 * s}, "foot_l": {"x": 30},
                  "thigh_r": {"x": -2 - 2 * sin(t, 1, .25)}, "shin_r": {"x": 6}, "foot_r": {"x": 35},
                  "hair1": {"x": 3 * s, "z": 2 * sin(t, 1, .2)}, "hair2": {"x": 5 * sin(t, 1, -.15), "z": 4 * s},
                  "hair3": {"x": 8 * sin(t, 1, -.3), "z": 6 * sin(t, 1, -.2)}})
        return p

    def purifie(t):
        p = vol((t * 2) % 1.0)
        e = cles(t, [(0, 0), (.2, 0), (.42, 1), (.75, 1), (1, 0)])
        bas = ((.5, .02, -.86), (.55, -.2, -.8), (.55, -.25, -.75))
        coeur = ((.55, -.6, -.55), (-.55, -.8, .2), (-.6, -.55, .55))       # mains jointes devant la poitrine
        offre = ((.8, -.45, .2), (.6, -.6, .55), (.45, -.5, .75))           # bras ouverts vers la fontaine
        pose = [cles_d(t, [(0, bas[i]), (.2, coeur[i]), (.3, coeur[i]), (.45, offre[i]), (.75, offre[i]), (1, bas[i])]) for i in range(3)]
        p.update(paire(*pose))
        p["wing_l"] = {"z": p["wing_l"]["z"] * (1 - e) - 22 * e}
        p["wing_r"] = {"z": p["wing_r"]["z"] * (1 - e) + 22 * e}
        p["pelvis"] = {"move": (0, 0, .08 * e + .008 * sin(t, 3))}
        p["hair1"] = {"x": 3 * sin(t, 3) + cles(t, [(0, 0), (.22, -12), (.45, 16), (.75, 16), (1, 0)])}
        p["chest"] = {"x": -12 * e}
        p["head"] = {"x": cles(t, [(0, 0), (.22, 12), (.45, -16), (.75, -16), (1, 0)])}
        p["thigh_l"] = {"x": -14 + 12 * e}; p["shin_l"] = {"x": 26 - 20 * e}
        return p

    CLIPS = (("Vol", 60, vol), ("Purifie", 150, purifie))
else:
    def repos(t):
        s = sin(t)
        p = paire((.62, 0, -.78 + .02 * s), (.42, -.35 - .02 * s, -.84), vrille=60)
        p["forearm_r"]["d"] = (-.35, -.62, -.70 + .02 * s)
        p["hand_r"]["d"] = p["forearm_r"]["d"]
        p.update({"pelvis": {"move": (0, 0, -.006 * (1 + s))}, "chest": {"x": 2.2 * s},
                  "head": {"x": -2 * sin(t, 1, -.1), "z": 9 * cles(t, [(0, 0), (.3, 0), (.45, 1), (.65, 1), (.8, 0), (1, 0)])}})
        return p

    def forge(t):
        # armement lent, frappe seche, rebond
        K = lambda pret, haut, choc: cles_d(t, [(0, pret), (.45, haut), (.55, haut), (.66, choc), (.74, (choc[0], choc[1], choc[2] + .18)), (1, pret)])
        bu = K((-.62, -.45, -.64), (-.95, -.05, .30), (-.55, -.70, -.45))
        bf = K((-.20, -.97, -.10), (-.75, -.05, .66), (-.10, -.93, -.35))
        buste = cles(t, [(0, 10), (.55, -7), (.66, 20), (.74, 16), (1, 10)])
        choc = cles(t, [(0, 0), (.62, 0), (.66, 1), (.8, 0), (1, 0)])
        p = {"upperarm_r": {"d": bu}, "forearm_r": {"d": bf, "vrille": -45}, "hand_r": {"d": bf, "vrille": -45},
             "upperarm_l": {"d": (.62, -.42, -.66)}, "forearm_l": {"d": (.12, -.96, -.22), "vrille": 30},
             "hand_l": {"d": (.05, -.97, -.2), "vrille": 30}}
        p.update({"pelvis": {"move": (0, 0, -.022 - .016 * choc)},
                  "thigh_l": {"x": -10}, "shin_l": {"x": 16}, "thigh_r": {"x": -10}, "shin_r": {"x": 16},
                  "spine": {"x": buste * .5}, "chest": {"x": buste * .6, "z": cles(t, [(0, 0), (.55, -10), (.66, 8), (1, 0)])},
                  "head": {"x": -buste * .7}})
        return p

    CLIPS = (("Attente", 120, repos), ("Forge", 45, forge))


def joindre(objet):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    objet.select_set(True); me_obj.select_set(True)
    bpy.context.view_layer.objects.active = me_obj
    bpy.ops.object.join()


# ---------------------------------------------------------------- ailes : deux plans textures (alpha)
if FEE:
    src = bpy.data.images.load(ROOT + "Fee_ailes/auto/concept.png")
    Wi, Hi = src.size
    px = np.array(src.pixels[:], dtype=np.float32).reshape(Hi, Wi, 4)[::-1]      # ligne 0 = haut
    rgb = px[..., :3]
    blanc = (rgb.min(2) > .93) & ((rgb.max(2) - rgb.min(2)) < .09)
    fond = np.zeros_like(blanc)
    fond[0], fond[-1], fond[:, 0], fond[:, -1] = blanc[0], blanc[-1], blanc[:, 0], blanc[:, -1]
    while True:
        g = fond.copy()
        g[1:] |= fond[:-1]; g[:-1] |= fond[1:]; g[:, 1:] |= fond[:, :-1]; g[:, :-1] |= fond[:, 1:]
        g &= blanc
        if g.sum() == fond.sum():
            break
        fond = g
    sat = rgb.max(2) - rgb.min(2)
    alpha = np.where(fond, 0.0, np.clip(.92 - sat * .35, .55, .92))
    ys, xs = np.nonzero(~fond)
    x1, x2, y1, y2 = xs.min(), xs.max(), ys.min(), ys.max()
    tex = bpy.data.images.new("T_Fee_Ailes", Wi, Hi, alpha=True)
    tex.pixels = np.dstack([rgb, alpha])[::-1].astype(np.float32).ravel()
    os.makedirs(exp, exist_ok=True)
    tex.filepath_raw = exp + "/T_Fee_Ailes.png"; tex.file_format = "PNG"; tex.save()
    mat = bpy.data.materials.new("M_Fee_Ailes"); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = tex
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tn.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = .35
    mat.surface_render_method = "BLENDED"
    k = .43 / (x2 - x1)
    cx, cy = (x1 + x2) / 2, y1 + (y2 - y1) * .52
    for s, c in ((1, "l"), (-1, "r")):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        NX, NY = 6, 8
        xa, xb = cx, (x2 if s > 0 else x1)
        grille = []
        for j in range(NY + 1):
            ligne = []
            for i in range(NX + 1):
                u = xa + (xb - xa) * i / NX; v = y1 + (y2 - y1) * j / NY
                dx = (u - cx) * k
                p = bm.verts.new((dx, .03 + abs(dx) * .28, .285 + (cy - v) * k))
                ligne.append((p, (u / Wi, 1 - v / Hi)))
            grille.append(ligne)
        for j in range(NY):
            for i in range(NX):
                q = [grille[j][i], grille[j][i + 1], grille[j + 1][i + 1], grille[j + 1][i]]
                if s > 0:
                    q = q[::-1]
                f = bm.faces.new([a[0] for a in q])
                for loop, a in zip(f.loops, q):
                    loop[uvl].uv = a[1]
        m = bpy.data.meshes.new("Aile_" + c); bm.to_mesh(m); bm.free()
        m.materials.append(mat)
        o = bpy.data.objects.new("Aile_" + c, m); bpy.context.scene.collection.objects.link(o)
        o.vertex_groups.new(name="wing_" + c).add(list(range(len(m.vertices))), 1.0, "REPLACE")
        m.uv_layers[0].name = me.uv_layers[0].name
        joindre(o)
else:
    with bpy.data.libraries.load("C:/AI/Blender/Nain_marteau/SK_Nain_marteau_T05_final.blend") as (df, dt):
        dt.objects = ["SK_Nain_marteau"]
    mar = dt.objects[0]; bpy.context.scene.collection.objects.link(mar)
    mar.parent = None
    # le marteau est place dans la main en position de travail, puis ramene dans le repere de la pose de repos
    appliquer(forge(0)); bpy.context.view_layer.update()
    main = arm.pose.bones["hand_r"]
    prise = main.head.lerp(main.tail, .45)
    delta = main.matrix @ main.bone.matrix_local.inverted()
    M = Matrix.Translation(prise) @ Matrix.Rotation(math.radians(22), 4, "X") @ Matrix.Translation((0, 0, -.11))
    mar.data.transform(delta.inverted() @ M @ mar.matrix_world); mar.matrix_world = Matrix.Identity(4)
    mar.vertex_groups.clear()
    mar.vertex_groups.new(name="hand_r").add(list(range(len(mar.data.vertices))), 1.0, "REPLACE")
    mar.data.uv_layers[0].name = me.uv_layers[0].name
    mar.data.materials[0].name = "M_Nain_marteau"
    joindre(mar)

me_obj.parent = arm
mod = me_obj.modifiers.new("Armature", "ARMATURE"); mod.object = arm

arm.animation_data_create()
for nom, images, pose in CLIPS:
    a = bpy.data.actions.new("A_%s_%s" % (N, nom)); a.use_fake_user = True
    arm.animation_data.action = a
    for f in range(images + 1):
        appliquer(pose(f / images))
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("location", frame=f)

arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
rapport.update({"sommets": len(me_obj.data.vertices), "tris": sum(len(p.vertices) - 2 for p in me_obj.data.polygons),
                "materiaux": [m.name for m in me_obj.data.materials], "clips": [a.name for a in bpy.data.actions]})
print("@@JSON@@" + json.dumps(rapport))
