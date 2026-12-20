import sys
HEAD='''# {N} T11 etape 2 -- squelette simple + skinning par zones (deterministe, sans chaleur) ; genere pour la session art du 20/12/2026
#   {doc}
# Usage : run_in_blender.py --blend SK_{N}_T05_final.blend t11_02_rig.py -- <blend_sortie>
import bpy, json, sys

out = sys.argv[sys.argv.index("--") + 1]
lo = bpy.data.objects["SK_{N}"]; me = lo.data
hi = bpy.data.objects.get("SK_{N}_high")
if hi: hi.hide_set(False); hi.select_set(False)

arm_data = bpy.data.armatures.new("SKEL_{N}")
arm = bpy.data.objects.new("Armature_{N}", arm_data)
bpy.context.scene.collection.objects.link(arm)
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_data.edit_bones
def os_(nom, h, t, parent=None, deform=True):
    b = eb.new(nom); b.head = h; b.tail = t; b.roll = 0
    if parent: b.parent = eb[parent]
    b.use_deform = deform
{bones}
bpy.ops.object.mode_set(mode="OBJECT")

lo.parent = arm
m = lo.modifiers.new("Armature", "ARMATURE"); m.object = arm
for g in list(lo.vertex_groups): lo.vertex_groups.remove(g)
G = {{n: lo.vertex_groups.new(name=n) for n in {groups}}}
cl = lambda x: max(0.0, min(1.0, x))
for v in me.vertices:
    x, y, z = v.co
    w = {{}}
{weights}
    reste = 1 - sum(w.values())
    if reste > 1e-4: w["{rest}"] = reste
    for n, p in w.items(): G[n].add([v.index], p, "REPLACE")

sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {{g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({{"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}}))
'''
HEAD_AUTO = HEAD[:HEAD.index("lo.parent = arm")] + '''for o in bpy.context.selected_objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sans_poids = sum(1 for v in me.vertices if not any(g.weight > 1e-4 for g in v.groups))
par_os = {{g.name: sum(1 for v in me.vertices for x in v.groups if x.group == g.index and x.weight > 0.01) for g in lo.vertex_groups}}
if hi: hi.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({{"ok": True, "os": [b.name for b in arm_data.bones], "sommets_sans_poids": sans_poids, "sommets_par_os": par_os}}))
'''

def write(N, doc, bones, groups, weights, rest, auto=False):
    b="\n".join(bones)
    w="\n".join("    "+l for l in weights.strip("\n").split("\n"))
    open(f"C:/Users/nmarc/Documents/Unreal Projects/SoM_250617/Art/Source/{N}/t11_02_rig.py","w",encoding="utf-8").write(
        (HEAD_AUTO if auto else HEAD).format(N=N,doc=doc,bones=b,groups=repr(tuple(groups)),weights=w,rest=rest))
