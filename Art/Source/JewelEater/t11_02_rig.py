# JewelEater T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   Jewel Eater v1 : regarde -Y, quadrupede. Skin auto. cou/tete, queue, pattes avant (griffes) et arriere 2 segments.
# Usage : run_in_blender.py --blend SK_JewelEater_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_JewelEater"]; me = lo.data
hi = bpy.data.objects.get("SK_JewelEater_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_JewelEater")
arm = bpy.data.objects.new("Armature_JewelEater", arm_data)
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
os_("body", (0, 0.1, 0.65), (0, 0.3, 0.65), "root", deform=False)
os_("body_squash", (0, 0.1, 0.25), (0, 0.1, 1.15), "body")
os_("neck", (0, -0.6, 0.75), (0, -0.9, 0.7), "body")
os_("head", (0, -0.9, 0.7), (0, -1.45, 0.55), "neck")
os_("tail1", (0, 1.0, 0.7), (0, 1.35, 0.55), "body")
os_("leg_fl_up", (0.7, -0.6, 0.72), (0.95, -0.9, 0.35), "body")
os_("leg_fl_lo", (0.95, -0.9, 0.35), (1.1, -1.35, 0.1), "leg_fl_up")
os_("leg_bl_up", (0.6, 0.8, 0.65), (0.75, 0.85, 0.3), "body")
os_("leg_bl_lo", (0.75, 0.85, 0.3), (0.8, 0.95, 0.05), "leg_bl_up")
os_("leg_fr_up", (-0.7, -0.6, 0.72), (-0.95, -0.9, 0.35), "body")
os_("leg_fr_lo", (-0.95, -0.9, 0.35), (-1.1, -1.35, 0.1), "leg_fr_up")
os_("leg_br_up", (-0.6, 0.8, 0.65), (-0.75, 0.85, 0.3), "body")
os_("leg_br_lo", (-0.75, 0.85, 0.3), (-0.8, 0.95, 0.05), "leg_br_up")
bpy.ops.object.mode_set(mode="OBJECT")

for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}))
