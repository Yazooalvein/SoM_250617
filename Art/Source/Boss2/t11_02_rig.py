# Boss2 T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Boss2 v2 : regarde -Y. Skin auto. torso+face, 6 pattes a 2 segments (pattes_av/mi/ar), faux 3 segments (faux) sous shoulder_* non deformant.
# Usage : run_in_blender.py --blend SK_Boss2_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Boss2"]; me = lo.data
hi = bpy.data.objects.get("SK_Boss2_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Boss2")
arm = bpy.data.objects.new("Armature_Boss2", arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, deform=True):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]
    b.use_deform = deform
os_("root", (0, 0, 0), (0, 0.4, 0), deform=False)
os_("body", (0, 0, 0.7), (0, 0, 1.0), "root", deform=False)
os_("torso", (0, 0, 0.45), (0, 0, 1.2), "body")
os_("face", (0, -0.35, 0.95), (0, -0.66, 0.95), "torso")
os_("leg_fl_up", (0.35, -0.45, 0.65), (0.48, -0.45, 0.38), "body")
os_("leg_fl_lo", (0.48, -0.45, 0.38), (0.65, -0.45, 0.02), "leg_fl_up")
os_("leg_ml_up", (0.35, 0.1, 0.65), (0.48, 0.1, 0.38), "body")
os_("leg_ml_lo", (0.48, 0.1, 0.38), (0.65, 0.1, 0.02), "leg_ml_up")
os_("leg_bl_up", (0.35, 0.55, 0.65), (0.48, 0.55, 0.38), "body")
os_("leg_bl_lo", (0.48, 0.55, 0.38), (0.65, 0.55, 0.02), "leg_bl_up")
os_("shoulder_l", (0.4, -0.15, 1.05), (0.5, -0.16, 1.1), "body", deform=False)
os_("scythe1_l", (0.4, -0.15, 1.05), (0.55, -0.17, 1.15), "shoulder_l")
os_("scythe2_l", (0.55, -0.17, 1.15), (0.7, -0.18, 1.25), "scythe1_l")
os_("scythe3_l", (0.7, -0.18, 1.25), (0.85, -0.2, 1.35), "scythe2_l")
os_("leg_fr_up", (-0.35, -0.45, 0.65), (-0.48, -0.45, 0.38), "body")
os_("leg_fr_lo", (-0.48, -0.45, 0.38), (-0.65, -0.45, 0.02), "leg_fr_up")
os_("leg_mr_up", (-0.35, 0.1, 0.65), (-0.48, 0.1, 0.38), "body")
os_("leg_mr_lo", (-0.48, 0.1, 0.38), (-0.65, 0.1, 0.02), "leg_mr_up")
os_("leg_br_up", (-0.35, 0.55, 0.65), (-0.48, 0.55, 0.38), "body")
os_("leg_br_lo", (-0.48, 0.55, 0.38), (-0.65, 0.55, 0.02), "leg_br_up")
os_("shoulder_r", (-0.4, -0.15, 1.05), (-0.5, -0.16, 1.1), "body", deform=False)
os_("scythe1_r", (-0.4, -0.15, 1.05), (-0.55, -0.17, 1.15), "shoulder_r")
os_("scythe2_r", (-0.55, -0.17, 1.15), (-0.7, -0.18, 1.25), "scythe1_r")
os_("scythe3_r", (-0.7, -0.18, 1.25), (-0.85, -0.2, 1.35), "scythe2_r")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
