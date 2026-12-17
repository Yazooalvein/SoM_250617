# Sporgnon T11 etape 2 -- squelette simple du champignon + skinning par zones (deterministe, sans chaleur)
#   Os : root (sol, non deformant) > body (mouvement, non deformant)
#        body > body_squash (pied-corps, porte l'ecrasement) ; body > cap (chapeau, rigide) ; body > foot_l / foot_r
#   Sporgnon regarde -Y : sa gauche = +X -> suffixe _l en X positif.
#   Mesures (SK_Sporgnon 1,1 m, origine au sol au centre) : pieds z < 0,09 (x -0,3..0,3) ; corps z 0,1..0,45 (r 0,3) ;
#   chapeau z 0,45..1,1 (r 0,51), dessous du bord vers z 0,5.
#   Poids : cap = rampe z 0,44 -> 0,56 ; pieds = rampe z 0,15 -> 0,07 (|x| > 0,03, cote par le signe de x) ; reste body_squash.
# Usage : run_in_blender.py --blend SK_Sporgnon_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Sporgnon"]; me = lo.data
hi = bpy.data.objects.get("SK_Sporgnon_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Sporgnon")
arm = bpy.data.objects.new("Armature_Sporgnon", arm_data)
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
os_("body", (0, 0, 0.12), (0, 0, 0.45), "root", deform=False)
os_("body_squash", (0, 0, 0.02), (0, 0, 0.45), "body")
os_("cap", (0, 0, 0.5), (0, 0, 1.05), "body")
for s, c in ((1, "l"), (-1, "r")):
    os_(f"foot_{c}", (0.15 * s, 0.0, 0.14), (0.15 * s, -0.16, 0.03), "body")
bpy.ops.object.mode_set(mode="OBJECT")

lo.parent = arm
m = lo.modifiers.new("Armature", "ARMATURE"); m.object = arm
for g in list(lo.vertex_groups): lo.vertex_groups.remove(g)
G = {n: lo.vertex_groups.new(name=n) for n in ("body_squash", "cap", "foot_l", "foot_r")}
cl = lambda x: max(0.0, min(1.0, x))
for v in me.vertices:
    x, y, z = v.co
    w = {}
    wc = cl((z - 0.44) / 0.12)
    wf = cl((0.15 - z) / 0.08) if abs(x) > 0.03 else 0.0
    if wc > 0: w["cap"] = wc
    if wf > 0: w["foot_l" if x > 0 else "foot_r"] = wf * (1 - wc)
    reste = 1 - sum(w.values())
    if reste > 1e-4: w["body_squash"] = reste
    for n, p in w.items(): G[n].add([v.index], p, "REPLACE")

sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
