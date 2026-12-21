# ChobinHood T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Chobin Hood v1 : regarde -Y, 2 pieds. Skin auto. head, oreilles, queue 3 segments, bras 2 segments, jambes 2 segments + pieds.
# Usage : run_in_blender.py --blend SK_ChobinHood_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_ChobinHood"]; me = lo.data
hi = bpy.data.objects.get("SK_ChobinHood_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_ChobinHood")
arm = bpy.data.objects.new("Armature_ChobinHood", arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, deform=True):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]
    b.use_deform = deform
os_("root", (-0.06, 0, 0), (-0.06, 0.3, 0), deform=False)
os_("body", (-0.06, 0, 0.30), (-0.06, 0, 0.42), "root", deform=False)
os_("body_squash", (-0.06, 0, 0.30), (-0.06, 0, 0.60), "body")
os_("head", (-0.06, 0, 0.60), (-0.06, -0.03, 0.84), "body")
os_("tail1", (-0.06, 0.08, 0.28), (-0.06, 0.20, 0.22), "body")
os_("tail2", (-0.06, 0.20, 0.22), (-0.06, 0.32, 0.20), "tail1")
os_("tail3", (-0.06, 0.32, 0.20), (-0.06, 0.42, 0.26), "tail2")
os_("ear_l", (0.03, 0, 0.82), (0.06, 0, 1.0), "head")
os_("arm_up_l", (0.11000000000000001, 0, 0.56), (0.16, -0.04, 0.42), "body")
os_("arm_lo_l", (0.16, -0.04, 0.42), (0.18, -0.16, 0.36), "arm_up_l")
os_("leg_up_l", (0.03, 0, 0.30), (0.04000000000000001, 0, 0.16), "body")
os_("leg_lo_l", (0.04000000000000001, 0, 0.16), (0.04000000000000001, 0, 0.05), "leg_up_l")
os_("foot_l", (0.04000000000000001, 0, 0.05), (0.04000000000000001, -0.12, 0.02), "leg_lo_l")
os_("ear_r", (-0.15, 0, 0.82), (-0.18, 0, 1.0), "head")
os_("arm_up_r", (-0.23, 0, 0.56), (-0.28, -0.04, 0.42), "body")
os_("arm_lo_r", (-0.28, -0.04, 0.42), (-0.3, -0.16, 0.36), "arm_up_r")
os_("leg_up_r", (-0.15, 0, 0.30), (-0.16, 0, 0.16), "body")
os_("leg_lo_r", (-0.16, 0, 0.16), (-0.16, 0, 0.05), "leg_up_r")
os_("foot_r", (-0.16, 0, 0.05), (-0.16, -0.12, 0.02), "leg_lo_r")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
