# Loup T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Loup v2 : regarde -Y, gauche = +X. Skin auto. cou/tete/machoire, oreilles, queue 3 segments, pattes 2 segments.
# Usage : run_in_blender.py --blend SK_Loup_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Loup"]; me = lo.data
hi = bpy.data.objects.get("SK_Loup_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Loup")
arm = bpy.data.objects.new("Armature_Loup", arm_data)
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
os_("body", (0, 0, 0.45), (0, 0.2, 0.45), "root", deform=False)
os_("body_squash", (0, 0.05, 0.3), (0, 0.05, 0.62), "body")
os_("neck", (0, -0.2, 0.62), (0, -0.3, 0.72), "body")
os_("head", (0, -0.3, 0.72), (0, -0.52, 0.7), "neck")
os_("jaw", (0, -0.38, 0.66), (0, -0.55, 0.62), "head")
os_("tail1", (0, 0.3, 0.54), (0, 0.4, 0.52), "body")
os_("tail2", (0, 0.4, 0.52), (0, 0.5, 0.5), "tail1")
os_("tail3", (0, 0.5, 0.5), (0, 0.56, 0.47), "tail2")
os_("ear_l", (0.1, -0.34, 0.78), (0.15, -0.36, 0.9), "head")
os_("leg_fl_up", (0.13, -0.19, 0.42), (0.14, -0.19, 0.22), "body")
os_("leg_fl_lo", (0.14, -0.19, 0.22), (0.15, -0.19, 0.02), "leg_fl_up")
os_("leg_bl_up", (0.14, 0.3, 0.42), (0.15000000000000002, 0.3, 0.22), "body")
os_("leg_bl_lo", (0.15000000000000002, 0.3, 0.22), (0.16, 0.3, 0.02), "leg_bl_up")
os_("ear_r", (-0.1, -0.34, 0.78), (-0.15, -0.36, 0.9), "head")
os_("leg_fr_up", (-0.13, -0.19, 0.42), (-0.14, -0.19, 0.22), "body")
os_("leg_fr_lo", (-0.14, -0.19, 0.22), (-0.15, -0.19, 0.02), "leg_fr_up")
os_("leg_br_up", (-0.14, 0.3, 0.42), (-0.15000000000000002, 0.3, 0.22), "body")
os_("leg_br_lo", (-0.15000000000000002, 0.3, 0.22), (-0.16, 0.3, 0.02), "leg_br_up")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
