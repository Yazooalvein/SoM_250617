# Meshes d'effets de la fontaine sacree : 4 jets d'eau (UV.x = longueur) et 150 eclats dores (UV.x = phase aleatoire).
import bpy, bmesh, math, random, json
from mathutils import Vector
random.seed(3)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

def objet(nom, verts, faces, uvs):
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new()
    for p in me.polygons:
        for li, co in zip(p.loop_indices, uvs[p.index]): uv.data[li].uv = co
    ob = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(ob)
    return ob

V, F, U = [], [], []
S, C = 24, 6
for j in range(4):
    a = math.radians(-45 + 90 * j)
    pts = []
    for k in range(S + 1):
        t = k / S; r = 0.05 + 0.24 * t
        pts.append(Vector((r * math.cos(a), r * math.sin(a), 1.22 + 0.24 * t - 0.62 * t * t)))
    base = len(V)
    for k, p in enumerate(pts):
        d = (pts[min(k + 1, S)] - pts[max(k - 1, 0)]).normalized()
        n1 = d.orthogonal().normalized(); n2 = d.cross(n1)
        ep = 0.011 + 0.008 * k / S
        for c in range(C):
            w = 6.2831853 * c / C
            V.append(p + (n1 * math.cos(w) + n2 * math.sin(w)) * ep)
    for k in range(S):
        for c in range(C):
            i0, i1 = base + k * C + c, base + k * C + (c + 1) % C
            F.append((i0, i1, i1 + C, i0 + C))
            U.append([(k / S, c / C), (k / S, (c + 1) / C), ((k + 1) / S, (c + 1) / C), ((k + 1) / S, c / C)])
objet("SM_FontaineJets", V, F, U)

V, F, U = [], [], []
for i in range(150):
    a, r = random.uniform(0, 6.283), random.uniform(0.3, 0.95)
    c = Vector((r * math.cos(a), r * math.sin(a), random.uniform(0.05, 1.2)))
    s = random.uniform(0.005, 0.012); b = len(V); ph = random.random()
    V += [c + Vector(v) * s for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.6), (0, 0, -1.6))]
    for tri in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
        F.append(tuple(b + k for k in tri)); U.append([(ph, 0)] * 3)
objet("SM_FontaineEclats", V, F, U)
bpy.ops.wm.save_as_mainfile(filepath="C:/AI/Blender/Fontaine_FX/fx.blend")
print("@@JSON@@" + json.dumps({"ok": True}))
