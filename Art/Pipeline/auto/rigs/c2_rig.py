# Rig generique du bestiaire cendre / sable : os places en fractions de la boite du maillage, poids par distance aux segments.
# Inclus par Art/Source/<N>/t11_02_rig.py qui definit NAME et ARCH (quad, biped, multi, blob, worm).
import bpy, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_" + NAME]; me = lo.data
hi = bpy.data.objects.get("SK_" + NAME + "_high")
co = [v.co.copy() for v in me.vertices]
mn = Vector([min(c[i] for c in co) for i in range(3)]); mx = Vector([max(c[i] for c in co) for i in range(3)])
W, D, H = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
P = lambda x, y, z: (cx + x * W, cy + y * D, z * H)      # y negatif = avant

# (nom, tete, queue, parent, deforme, rayon d'influence, filtre)
B = [("root", P(0, 0, 0), P(0, .2, 0), None, False, 1, None),
     ("body", P(0, 0, .4), P(0, .2, .4), "root", False, 1, None)]
def os_(n, h, t, parent="body", r=1.0, f=None): B.append((n, h, t, parent, True, r, f))
def cote(s, seuil_x=0.0, zmax=9.0, zmin=-9.0):
    return lambda v: (v.x - cx) * s > seuil_x * W and zmin * H < v.z < zmax * H

if ARCH == "quad":
    os_("body_squash", P(0, 0, .3), P(0, 0, .7), r=2.2)
    os_("head", P(0, -.2, .6), P(0, -.45, .6), r=1.8, f=lambda v: v.y < cy - .12 * D)
    os_("tail1", P(0, .28, .5), P(0, .39, .58), r=1.0, f=lambda v: v.y > cy + .25 * D)
    os_("tail2", P(0, .39, .58), P(0, .48, .68), "tail1", r=1.0, f=lambda v: v.y > cy + .34 * D)
    for s, c in ((1, "l"), (-1, "r")):
        for nm, y in (("f", -.17), ("b", .2)):
            f = cote(s, .04, .42)
            os_(f"leg_{nm}{c}_up", P(.25 * s, y, .38), P(.27 * s, y, .18), r=.9, f=f)
            os_(f"leg_{nm}{c}_lo", P(.27 * s, y, .18), P(.29 * s, y - .02, .02), f"leg_{nm}{c}_up", r=.9, f=cote(s, .04, .24))
elif ARCH == "biped":
    os_("body_squash", P(0, 0, .25), P(0, 0, .52), r=1.8)
    os_("head", P(0, 0, .55), P(0, 0, .95), r=2.0, f=lambda v: v.z > .48 * H)
    os_("tail1", P(0, .2, .28), P(0, .46, .24), r=.8, f=lambda v: v.y > cy + .22 * D and v.z < .55 * H)
    for s, c in ((1, "l"), (-1, "r")):
        bras = [v for v in co if (v.x - cx) * s > 0 and .18 * H < v.z < .58 * H]
        main = max(bras, key=lambda v: (v.x - cx) * s)
        xm = abs(main.x - cx) / W
        ep = Vector(P(xm * .45 * s, 0, .48)); fin = Vector((cx + xm * .92 * s * W, main.y, main.z)); coude = (ep + fin) / 2
        os_(f"arm_up_{c}", tuple(ep), tuple(coude), r=.8, f=cote(s, xm * .45, .6, .14))
        os_(f"arm_lo_{c}", tuple(coude), tuple(fin), f"arm_up_{c}", r=.8, f=cote(s, xm * .55, .6, .14))
        os_(f"leg_up_{c}", P(.13 * s, 0, .27), P(.15 * s, 0, .13), r=.9, f=cote(s, .02, .27))
        os_(f"leg_lo_{c}", P(.15 * s, 0, .13), P(.16 * s, -.06, .02), f"leg_up_{c}", r=.9, f=cote(s, .02, .16))
elif ARCH == "multi":
    os_("body_squash", P(0, 0, .3), P(0, 0, .65), r=2.4)
    os_("tail1", P(0, .2, .45), P(0, .42, .7), r=1.0, f=lambda v: v.y > cy + .12 * D and abs(v.x - cx) < .2 * W and v.z > .35 * H)
    os_("tail2", P(0, .42, .7), P(0, .05, .95), "tail1", r=1.0, f=lambda v: v.z > .65 * H and abs(v.x - cx) < .2 * W)
    for s, c in ((1, "l"), (-1, "r")):
        for k, y in ((1, -.2), (2, .05), (3, .28)):
            os_(f"leg{k}_{c}", P(.2 * s, y * .7, .4), P(.46 * s, y, .03), r=.7, f=cote(s, .2, .55))
elif ARCH == "spider4":                     # boule sur 4 pattes aux coins
    os_("body_squash", P(0, 0, .35), P(0, 0, .75), r=2.6)
    for s, c in ((1, "l"), (-1, "r")):
        for k, y in ((1, -1), (2, 1)):
            f = lambda v, s=s, y=y: (v.x - cx) * s > .12 * W and (v.y - cy) * y > 0 and v.z < .36 * H
            os_(f"leg{k}_{c}", P(.26 * s, .26 * y, .34), P(.38 * s, .38 * y, .03), r=1.2, f=f)
elif ARCH == "adult":                       # humain a proportions adultes, cape dans le dos (os tail1)
    devant = lambda v: v.y < cy + .10 * D
    os_("body_squash", P(0, 0, .5), P(0, 0, .8), r=1.8)
    os_("head", P(0, 0, .85), P(0, 0, .99), r=1.6, f=lambda v: v.z > .83 * H and abs(v.x - cx) < .14 * W)
    os_("tail1", P(0, .2, .72), P(0, .38, .12), r=1.2, f=lambda v: not devant(v) and v.z < .72 * H)
    for s, c in ((1, "l"), (-1, "r")):
        bras = [v for v in co if (v.x - cx) * s > 0 and .44 * H < v.z < .62 * H and devant(v)]
        main = max(bras, key=lambda v: (v.x - cx) * s)
        xm = abs(main.x - cx) / W
        ep = Vector(P(.2 * s, 0, .78)); fin = Vector((cx + xm * .93 * s * W, main.y, main.z)); coude = (ep + fin) / 2
        f = lambda v, s=s: (v.x - cx) * s > .17 * W and .42 * H < v.z < .84 * H and devant(v)
        os_(f"arm_up_{c}", tuple(ep), tuple(coude), r=1.1, f=f)
        os_(f"arm_lo_{c}", tuple(coude), tuple(fin), f"arm_up_{c}", r=1.1, f=f)
        jambe = lambda v, s=s: (v.x - cx) * s > 0 and abs(v.x - cx) < .24 * W and v.z < .46 * H and devant(v)
        os_(f"leg_up_{c}", P(.08 * s, 0, .47), P(.09 * s, 0, .26), r=1.0, f=jambe)
        os_(f"leg_lo_{c}", P(.09 * s, 0, .26), P(.11 * s, -.06, .02), f"leg_up_{c}", r=1.0, f=lambda v, s=s: (v.x - cx) * s > 0 and abs(v.x - cx) < .26 * W and v.z < .28 * H and devant(v))
elif ARCH == "blob":
    os_("body_squash", P(0, 0, .1), P(0, 0, .65), r=1.0)
    os_("top", P(0, 0, .72), P(0, 0, .98), "body_squash", r=.6, f=lambda v: v.z > .72 * H)
elif ARCH == "worm":
    pts = [P(0, .46, .12), P(0, .27, .17), P(0, .06, .28), P(0, -.1, .55), P(0, -.28, .82)]
    os_("body_squash", P(0, .1, .08), P(0, .1, .3), r=1.0)
    os_("seg1", pts[2], pts[1], r=1.4); os_("seg2", pts[1], pts[0], "seg1", r=1.4)
    os_("seg3", pts[2], pts[3], r=1.6); os_("head", pts[3], pts[4], "seg3", r=1.8)

arm_data = bpy.data.armatures.new("SKEL_" + NAME)
arm = bpy.data.objects.new("Armature_" + NAME, arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for n, h, t, parent, deform, r, f in B:
    b = arm_data.edit_bones.new(n); b.head = h; b.tail = t; b.roll = 0; b.use_deform = deform
    if parent: b.parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")

lo.parent = arm
m = lo.modifiers.new("Armature", "ARMATURE"); m.object = arm
for g in list(lo.vertex_groups): lo.vertex_groups.remove(g)
D_ = [(n, Vector(h), Vector(t), r, f) for n, h, t, parent, deform, r, f in B if deform]
G = {d[0]: lo.vertex_groups.new(name=d[0]) for d in D_}
principal = "body_squash"
def dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
    return (p - a - ab * t).length
for v in me.vertices:
    c = []
    for n, a, b, r, f in D_:
        if f and not f(v.co): continue
        c.append((1.0 / (dist(v.co, a, b) / r / H + 0.03) ** 5, n))
    c.sort(reverse=True); c = c[:3] or [(1.0, principal)]
    s = sum(w for w, _ in c)
    for w, n in c: G[n].add([v.index], w / s, "REPLACE")

# lissage des poids (coutures franches entre filtres)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.5, repeat=24 if ARCH == "adult" else 6)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "dim": [round(W, 2), round(D, 2), round(H, 2)]}))
