# Apres le skin auto : la tete greffee (attribut est_tete) et ses meches suivent l'os head, sans influence des epaules.
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects['SK_Hero']; arm = bpy.data.objects['Armature']
b = arm.data.bones['head']; hz = b.head_local.z; hy = b.head_local.y
est = o.data.attributes['est_tete'].data
vs = set(i for p in o.data.polygons if est[p.index].value for i in p.vertices)
def grp(n): return o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
tete, cou = grp('head'), grp('neck_02')
n = 0
for i in vs:
    c = o.data.vertices[i].co
    loin = (c.x ** 2 + (c.y - hy) ** 2) ** 0.5 > 0.065           # meches
    w = 1.0 if loin or c.z > hz + 0.02 else max(0.0, min(1.0, (c.z - (hz - 0.03)) / 0.05))
    for g in list(o.data.vertices[i].groups): o.vertex_groups[g.group].remove([i])
    if w > 0: tete.add([i], w, 'REPLACE')
    if w < 1: cou.add([i], 1 - w, 'REPLACE')
    n += 1
vides = sum(1 for v in o.data.vertices if not v.groups)
print('TETE', n, 'sommets ; sans poids', vides)
bpy.ops.wm.save_as_mainfile(filepath=out)
