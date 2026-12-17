# Dardelle T11 etape 2 -- squelette simple de la guepe + skinning par zones (deterministe, sans chaleur)
#   Os : root (sol, non deformant) > body (mouvement, non deformant)
#        body > thorax ; body > head ; body > abdomen (abdomen + dard, rigide) ; body > wing_l / wing_r (2 ailes par cote)
#   Dardelle regarde -Y : sa gauche = +X -> suffixe _l en X positif. Antennes et pattes suivent tete et thorax.
#   Mesures (SK_Dardelle 1,18 m de long, origine au sol au centre) : tete y -0,59..-0,2 (z 0,33..0,83) ;
#   abdomen y 0..0,35 ; dard y 0,39..0,59 (z 0..0,22) ; ailes z > 0,8 et y > -0,15 (x jusqu'a 0,34).
#   abdomen > stinger (dard, masque en jeu quand il est tire : ENEMY-Types). L'altitude est tenue en jeu (BP_FlyingComponent).
# Usage : run_in_blender.py --blend SK_Dardelle_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Dardelle"]; me = lo.data
hi = bpy.data.objects.get("SK_Dardelle_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Dardelle")
arm = bpy.data.objects.new("Armature_Dardelle", arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, deform=True):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]
    b.use_deform = deform
os_("root", (0, 0, 0), (0, 0.3, 0), deform=False)
os_("body", (0, -0.12, 0.5), (0, -0.12, 0.75), "root", deform=False)
os_("thorax", (0, -0.2, 0.5), (0, 0.0, 0.5), "body")
os_("head", (0, -0.22, 0.55), (0, -0.55, 0.6), "body")
os_("abdomen", (0, -0.02, 0.48), (0, 0.38, 0.2), "body")
os_("stinger", (0, 0.38, 0.2), (0, 0.59, 0.05), "abdomen")
for s, c in ((1, "l"), (-1, "r")):
    os_(f"wing_{c}", (0.1 * s, -0.05, 0.76), (0.3 * s, 0.2, 1.02), "body")
bpy.ops.object.mode_set(mode="OBJECT")

lo.parent = arm
m = lo.modifiers.new("Armature", "ARMATURE"); m.object = arm
for g in list(lo.vertex_groups): lo.vertex_groups.remove(g)
G = {n: lo.vertex_groups.new(name=n) for n in ("thorax", "head", "abdomen", "stinger", "wing_l", "wing_r")}
cl = lambda x: max(0.0, min(1.0, x))
n_ailes = 0
for v in me.vertices:
    x, y, z = v.co
    w = {}
    ww = cl((z - 0.76) / 0.06) if (y > -0.15 and abs(x) > 0.02) else 0.0
    if ww > 0:
        w["wing_l" if x > 0 else "wing_r"] = ww; n_ailes += 1 if ww >= 1 else 0
    r = 1 - ww
    wh = cl((-0.17 - y) / 0.08) * r
    wa = cl((y + 0.04) / 0.1) * r
    if wh > 0: w["head"] = wh
    ws = cl((y - 0.37) / 0.03) * (1.0 if z < 0.26 else 0.0) * wa
    if ws > 0: w["stinger"] = ws
    if wa - ws > 0: w["abdomen"] = wa - ws
    reste = 1 - sum(w.values())
    if reste > 1e-4: w["thorax"] = reste
    for n, p in w.items(): G[n].add([v.index], p, "REPLACE")

sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids,
                               "sommets_aile_100": n_ailes, "sommets_par_os": par_os}))
