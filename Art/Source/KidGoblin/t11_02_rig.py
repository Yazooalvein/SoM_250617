# KidGoblin T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Kid Goblin v1 : regarde -Y, 2 pieds. Skin auto. head+jaw, oreilles, bras 2 segments, jambes 2 segments + pieds.
# Usage : run_in_blender.py --blend SK_KidGoblin_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_KidGoblin"]; me = lo.data
hi = bpy.data.objects.get("SK_KidGoblin_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_KidGoblin")
arm = bpy.data.objects.new("Armature_KidGoblin", arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, deform=True):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]
    b.use_deform = deform
os_("root", (0.075, 0, 0), (0.075, 0.3, 0), deform=False)
os_("body", (0.075, 0, 0.33), (0.075, 0, 0.45), "root", deform=False)
os_("body_squash", (0.075, 0, 0.33), (0.075, 0, 0.62), "body")
os_("head", (0.075, 0, 0.62), (0.075, -0.03, 0.9), "body")
os_("jaw", (0.075, -0.08, 0.68), (0.075, -0.2, 0.66), "head")
os_("ear_l", (0.175, 0, 0.92), (0.21500000000000002, 0, 1.08), "head")
os_("arm_up_l", (0.275, 0, 0.57), (0.375, 0, 0.43), "body")
os_("arm_lo_l", (0.375, 0, 0.43), (0.41500000000000004, -0.04, 0.29), "arm_up_l")
os_("leg_up_l", (0.195, 0, 0.33), (0.22499999999999998, 0, 0.17), "body")
os_("leg_lo_l", (0.22499999999999998, 0, 0.17), (0.245, 0, 0.05), "leg_up_l")
os_("foot_l", (0.245, 0, 0.05), (0.245, -0.14, 0.02), "leg_lo_l")
os_("ear_r", (-0.02500000000000001, 0, 0.92), (-0.06500000000000002, 0, 1.08), "head")
os_("arm_up_r", (-0.125, 0, 0.57), (-0.22499999999999998, 0, 0.43), "body")
os_("arm_lo_r", (-0.22499999999999998, 0, 0.43), (-0.265, -0.04, 0.29), "arm_up_r")
os_("leg_up_r", (-0.045, 0, 0.33), (-0.075, 0, 0.17), "body")
os_("leg_lo_r", (-0.075, 0, 0.17), (-0.09500000000000001, 0, 0.05), "leg_up_r")
os_("foot_r", (-0.09500000000000001, 0, 0.05), (-0.09500000000000001, -0.14, 0.02), "leg_lo_r")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
