# Blob T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Blob : body_squash porte tout l'ecrasement (hop, ecrasement), top = sommet du dome (os simple, ressort de gelee).
# Usage : run_in_blender.py --blend SK_Blob_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Blob"]; me = lo.data
hi = bpy.data.objects.get("SK_Blob_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Blob")
arm = bpy.data.objects.new("Armature_Blob", arm_data)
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
os_("body", (0, 0, 0.1), (0, 0, 0.3), "root", deform=False)
os_("body_squash", (0, 0, 0.02), (0, 0, 0.6), "body")
os_("top", (0, 0, 0.32), (0, 0, 0.62), "body")
bpy.ops.object.mode_set(mode="OBJECT")

lo.parent = arm
m = lo.modifiers.new("Armature", "ARMATURE"); m.object = arm
for g in list(lo.vertex_groups): lo.vertex_groups.remove(g)
G = {n: lo.vertex_groups.new(name=n) for n in ('body_squash', 'top')}
cl = lambda x: max(0.0, min(1.0, x))
for v in me.vertices:
    x, y, z = v.co
    w = {}
    wt = cl((z - 0.3) / 0.25)
    if wt > 0: w["top"] = wt
    reste = 1 - sum(w.values())
    if reste > 1e-4: w["body_squash"] = reste
    for n, p in w.items(): G[n].add([v.index], p, "REPLACE")

sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
