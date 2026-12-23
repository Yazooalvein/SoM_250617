# Niveau 2 : bague de fer, pointe de cristal mana, empennage cranté. Projectile Fleche (SM_Arme_Fleche) : tige + pointe + empennage, ~0,52 m, pointe vers -Y (comme les mobs, devant = +X dans UE), origine au centre.
# Atlas palette 3 cases (bois | fer | plume) ecrit par make_fleche_tex.py ; chaque piece est mappee sur le centre de sa case.
# Usage : run_in_blender.py --empty make_fleche.py -- <blend_sortie>
import bpy, bmesh, math, json, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
me = bpy.data.meshes.new("SM_Arme_Fleche_N2"); ob = bpy.data.objects.new("SM_Arme_Fleche_N2", me)
bpy.context.scene.collection.objects.link(ob)
bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
CASE = {"bois": 1 / 8, "fer": 3 / 8, "plume": 5 / 8, "cristal": 7 / 8}
def mapper(faces, case):
    for f in faces:
        for l in f.loops: l[uv].uv = (CASE[case], 0.5)

def anneau(y, r, n=8): return [bm.verts.new((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for i in range(n)]
def relier(a, b):
    n = len(a); return [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]

Y_NOCHE, Y_PLUME0, Y_PLUME1, Y_FER0, Y_POINTE = 0.26, 0.26, 0.15, -0.22, -0.30
# tige
a, b = anneau(Y_NOCHE, 0.0065), anneau(Y_FER0, 0.0065)
f = relier(a, b); f.append(bm.faces.new(a[::-1])); mapper(f, "bois")
# bague de fer a barbelures
r1, r2 = anneau(Y_FER0 + 0.03, 0.009), anneau(Y_FER0 - 0.005, 0.012)
mapper(relier(r1, r2), "fer")
for k in range(3):
    ang = 2 * math.pi * k / 3 + 0.5; dx, dz = math.cos(ang), math.sin(ang)
    p = [bm.verts.new((0.011 * dx, Y_FER0 - 0.005, 0.011 * dz)), bm.verts.new((0.030 * dx, Y_FER0 + 0.045, 0.030 * dz)), bm.verts.new((0.010 * dx, Y_FER0 + 0.012, 0.010 * dz))]
    q = [bm.verts.new(v.co) for v in p]
    mapper([bm.faces.new(p), bm.faces.new(q[::-1])], "fer")
# pointe de cristal (hexagonale)
c0, c1 = anneau(Y_FER0 - 0.005, 0.010, 6), anneau(Y_FER0 - 0.045, 0.018, 6); tip = bm.verts.new((0, Y_POINTE - 0.03, 0))
f = relier(c0, c1) + [bm.faces.new((c1[i], c1[(i + 1) % 6], tip)) for i in range(6)]
mapper(f, "cristal")
# empennage : 3 ailerons doubles faces, trapezes
fins = []
for k in range(3):
    ang = 2 * math.pi * k / 3; dx, dz = math.cos(ang), math.sin(ang)
    p = [bm.verts.new((0.0065 * dx, Y_PLUME0, 0.0065 * dz)), bm.verts.new((0.0065 * dx, Y_PLUME1, 0.0065 * dz)),
         bm.verts.new((0.038 * dx, Y_PLUME1 + 0.03, 0.038 * dz)), bm.verts.new((0.022 * dx, Y_PLUME1 + 0.07, 0.022 * dz)), bm.verts.new((0.040 * dx, Y_PLUME0 + 0.004, 0.040 * dz))]
    q = [bm.verts.new(v.co) for v in p]                         # face arriere sur sommets dupliques (double face)
    fins += [bm.faces.new(p), bm.faces.new(q[::-1])]
mapper(fins, "plume")
bm.normal_update(); bm.to_mesh(me); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=out)
print("@@JSON@@" + json.dumps({"ok": True, "tris": len(me.polygons), "dims": [round(d, 3) for d in ob.dimensions]}))
