# Chauvesouris T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Chauvesouris v2 : regarde -Y. Skin auto. torso, head+jaw, oreilles, ailes en V (wing1/wing2) + membrane (mem), pattes pendantes, queue 2 segments.
# Usage : run_in_blender.py --blend SK_Chauvesouris_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Chauvesouris"]; me = lo.data
hi = bpy.data.objects.get("SK_Chauvesouris_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Chauvesouris")
arm = bpy.data.objects.new("Armature_Chauvesouris", arm_data)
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
os_("body", (0, 0, 0.33), (0, 0, 0.5), "root", deform=False)
os_("torso", (0, 0.0, 0.2), (0, 0.0, 0.46), "body")
os_("head", (0, -0.04, 0.36), (0, -0.14, 0.36), "torso")
os_("jaw", (0, -0.1, 0.3), (0, -0.16, 0.28), "head")
os_("tail1", (0, 0.06, 0.2), (0, 0.14, 0.17), "torso")
os_("tail2", (0, 0.14, 0.17), (0, 0.21, 0.14), "tail1")
os_("ear_l", (0.07, -0.03, 0.45), (0.1, -0.03, 0.57), "head")
os_("wing1_l", (0.15, 0.0, 0.38), (0.3, 0.0, 0.6), "torso")
os_("wing2_l", (0.3, 0.0, 0.6), (0.42, 0.0, 0.8), "wing1_l")
os_("mem_l", (0.3, 0.0, 0.5), (0.4, 0.0, 0.14), "wing1_l")
os_("leg_l", (0.08, -0.05, 0.2), (0.09, -0.08, 0.02), "torso")
os_("ear_r", (-0.07, -0.03, 0.45), (-0.1, -0.03, 0.57), "head")
os_("wing1_r", (-0.15, 0.0, 0.38), (-0.3, 0.0, 0.6), "torso")
os_("wing2_r", (-0.3, 0.0, 0.6), (-0.42, 0.0, 0.8), "wing1_r")
os_("mem_r", (-0.3, 0.0, 0.5), (-0.4, 0.0, 0.14), "wing1_r")
os_("leg_r", (-0.08, -0.05, 0.2), (-0.09, -0.08, 0.02), "torso")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
