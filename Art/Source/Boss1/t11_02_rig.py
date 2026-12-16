# Boss1 T11 etape 2 -- squelette simple du boss (bipede trapu, deux bras-lames, carapace dorsale) + skinning
#   Os : root (sol, non deformant) > body (mouvement du corps, non deformant)
#        body > pelvis > chest > head ; chest > upperarm_l/r > forearm_l/r (main + lame, rigide)
#        pelvis > thigh_l/r > calf_l/r ; chest > cape (carapace dorsale)
#   Le boss regarde -Y : sa gauche = +X -> suffixes _l en X positif.
#   Positions mesurees par t11_01_analyse.py (SK_Boss1 a 4 m, origine au sol au centre).
#   Skinning : chaleur des os (ARMATURE_AUTO), puis lames forcees a 100 % sur forearm,
#   root et body non deformants, normalisation a 4 influences.
# Usage : run_in_blender.py --blend SK_Boss1_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_Boss1"]
me = lo.data
hi = bpy.data.objects.get("SK_Boss1_high")
if hi:
    hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_Boss1")
arm = bpy.data.objects.new("Armature_Boss1", arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, connect=False, deform=True):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]; b.use_connect = connect
    b.use_deform = deform
    return b
os_("root", (0, 0, 0), (0, 0.4, 0), deform=False)
os_("body", (0, -0.2, 1.15), (0, -0.2, 1.65), "root", deform=False)
os_("pelvis", (0, -0.2, 1.15), (0, -0.3, 2.0), "body")
os_("chest", (0, -0.3, 2.0), (0, -0.35, 2.9), "pelvis", connect=True)
os_("head", (0, -0.35, 2.95), (0, -0.65, 3.7), "chest")
os_("cape", (0, 0.45, 2.55), (0, 1.15, 0.5), "chest")
for s, c in ((1, "l"), (-1, "r")):
    os_(f"upperarm_{c}", (0.95 * s, -0.45, 2.75), (1.45 * s, -0.55, 2.25), "chest")
    os_(f"forearm_{c}", (1.45 * s, -0.55, 2.25), (1.5 * s, -0.85, 1.85), f"upperarm_{c}", connect=True)
    os_(f"thigh_{c}", (0.5 * s, -0.35, 1.25), (0.7 * s, -0.75, 0.65), "pelvis")
    os_(f"calf_{c}", (0.7 * s, -0.75, 0.65), (0.95 * s, -1.0, 0.15), f"thigh_{c}", connect=True)
bpy.ops.object.mode_set(mode="OBJECT")

# --- skinning par chaleur
for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
G = {g.name: g for g in lo.vertex_groups}

# lames rigides : 100 % forearm du cote
lame = {"l": [], "r": []}
for v in me.vertices:
    if abs(v.co.x) > 1.45 and v.co.y < -0.3:
        lame["l" if v.co.x > 0 else "r"].append(v.index)
for c, idx in lame.items():
    for g in lo.vertex_groups:
        g.remove(idx)
    G[f"forearm_{c}"].add(idx, 1.0, "REPLACE")

def normaliser():
    for v in me.vertices:
        gs = sorted(((x.group, x.weight) for x in v.groups if x.weight > 1e-4), key=lambda x: -x[1])
        for gi, _ in gs[4:]: lo.vertex_groups[gi].remove([v.index])
        gs = gs[:4]
        tot = sum(w for _, w in gs)
        if tot < 1e-4:
            G["pelvis"].add([v.index], 1.0, "REPLACE"); continue
        for gi, w in gs: lo.vertex_groups[gi].add([v.index], w / tot, "REPLACE")
normaliser()

sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
max_inf = max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices)
par_os = {g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}
if hi:
    hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "os": [b.name for b in arm_data.bones], "sommets_lames": {k: len(v) for k, v in lame.items()},
    "sommets_sans_poids": sans_poids, "influences_max": max_inf, "sommets_par_os": par_os}))
