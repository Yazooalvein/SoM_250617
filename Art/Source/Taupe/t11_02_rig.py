# Taupe T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Taupe v2 : regarde -Y, debout sur 2 pieds. Skin auto. head+jaw, crete 2 segments, bras 2 segments, pieds.
# Usage : run_in_blender.py --blend SK_Taupe_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Taupe"]; me = lo.data
hi = bpy.data.objects.get("SK_Taupe_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Taupe")
arm = bpy.data.objects.new("Armature_Taupe", arm_data)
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
os_("body", (0, 0, 0.3), (0, 0, 0.5), "root", deform=False)
os_("body_squash", (0, 0.0, 0.3), (0, 0.0, 0.62), "body")
os_("head", (0, 0.0, 0.62), (0, -0.04, 0.82), "body")
os_("jaw", (0, -0.1, 0.62), (0, -0.23, 0.6), "head")
os_("crest1", (0, 0.12, 0.7), (0, 0.18, 0.8), "head")
os_("crest2", (0, 0.18, 0.8), (0, 0.22, 0.92), "crest1")
os_("arm_up_l", (0.17, 0.0, 0.56), (0.22, -0.02, 0.34), "body")
os_("arm_lo_l", (0.22, -0.02, 0.34), (0.26, -0.04, 0.1), "arm_up_l")
os_("foot_l", (0.1, 0.0, 0.3), (0.12, -0.08, 0.02), "body")
os_("arm_up_r", (-0.17, 0.0, 0.56), (-0.22, -0.02, 0.34), "body")
os_("arm_lo_r", (-0.22, -0.02, 0.34), (-0.26, -0.04, 0.1), "arm_up_r")
os_("foot_r", (-0.1, 0.0, 0.3), (-0.12, -0.08, 0.02), "body")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
